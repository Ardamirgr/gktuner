"""Build the self-contained Windows desktop app, installer, ZIP and hashes.

Only explicit backend sources/resources are staged. Never collect ECU images,
personal definitions, captures, settings, caches or the backend working folders.
"""
import argparse
import ast
import hashlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Build-only dependency installs can live here without replacing the system
# GKBus used by logging. Metadata and private-runtime staging use this path too.
if (ROOT / '.build-tools/python').is_dir():
    sys.path.insert(0, str(ROOT / '.build-tools/python'))
STAGE = ROOT / 'build' / 'release-stage'
RUNTIME_PACKAGES = ('PyQt5', 'PyQtWebEngine', 'gkbus', 'can-isotp', 'python-can', 'gs-usb', 'pyusb',
                    'libusb-package', 'PyYAML', 'crcmod', 'alive-progress', 'plyer')
FLASHER_FILES = ('gui.py', 'gkflasher.py', 'bsl.py', 'ecu_definitions.py', '_version.py',
                 'gkflasher.yml', 'LICENSE', 'README.md', 'requirements.txt')
BOOT_FILES = ('simk43_rsw_fl2.bin', 'simk4x_bootstrap.bin', 'simk4x_kernel.bin',
              'simk4x_driver_i4_a29fx00bx.bin', 'simk4x_driver_v6_a29fx00bx.bin')
LOGGER_FILES = ('ccp_studio.py', 'ca663056_ccp_logger_v6.py', 'boost_can.py', 'requirements.txt', 'README.md')


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def validate_changelog(version, root=ROOT):
    """Stop a release before staging if its version history is missing or stale."""
    path = root / 'CHANGELOG.md'
    if not path.is_file():
        raise ValueError('Create CHANGELOG.md before building a release.')
    entries = list(re.finditer(r'^## \[(\d+\.\d+\.\d+)\][^\n]*\n(.*?)(?=^## |\Z)',
                              path.read_text(encoding='utf-8'), re.MULTILINE | re.DOTALL))
    versions = [entry.group(1) for entry in entries]
    if len(versions) != len(set(versions)):
        raise ValueError('CHANGELOG.md contains duplicate version headings.')
    if not versions or versions[0] != version:
        raise ValueError(f'Add a newest-first ## [{version}] entry to CHANGELOG.md before building this release.')
    if not re.search(r'^- \S', entries[0].group(2), re.MULTILINE):
        raise ValueError(f'Describe the changes for {version} in CHANGELOG.md before building this release.')
    releases = root / 'release'
    if releases.is_dir():
        missing = sorted(folder.name for folder in releases.iterdir()
                         if folder.is_dir() and re.fullmatch(r'\d+\.\d+\.\d+', folder.name)
                         and folder.name not in versions)
        if missing:
            raise ValueError('CHANGELOG.md is missing existing releases: ' + ', '.join(missing))


def stage_backends(flasher, logger):
    for name in FLASHER_FILES:
        copy_file(flasher / name, STAGE / 'backends' / 'GKFlasher' / name)
    for name in BOOT_FILES:
        copy_file(flasher / 'assets' / name, STAGE / 'backends' / 'GKFlasher' / 'assets' / name)
    for source in (flasher / 'flasher').rglob('*'):
        if source.is_file() and source.suffix in ('.py', '.ui', '.qss') and '__pycache__' not in source.parts:
            copy_file(source, STAGE / 'backends' / 'GKFlasher' / source.relative_to(flasher))
    for name in LOGGER_FILES:
        copy_file(logger / name, STAGE / 'backends' / 'CANLogger' / name)


def stage_catalog():
    source = STAGE / 'backends' / 'GKFlasher'
    values = {}
    for node in ast.parse((source / 'ecu_definitions.py').read_text(encoding='utf-8-sig')).body:
        if isinstance(node, ast.Assign):
            for name in node.targets:
                if isinstance(name, ast.Name) and name.id in ('ECU_IDENTIFICATION_TABLE', 'BAUDRATES'):
                    values[name.id] = ast.literal_eval(node.value)
    catalog = {'protocol': 1, 'ecus': [entry['ecu']['name'] for entry in values['ECU_IDENTIFICATION_TABLE']], 'rates': values['BAUDRATES']}
    (ROOT / 'gktuner/assets/gkflasher-catalog.json').write_text(json.dumps(catalog, indent=2), encoding='utf-8')


def stage_python_runtime(target):
    """Private interpreter/dependencies for running the selected, unmodified sources."""
    from packaging.requirements import Requirement
    base = Path(sys.base_prefix)
    for name in ('python.exe', 'python3.dll', f'python{sys.version_info.major}{sys.version_info.minor}.dll',
                 'vcruntime140.dll', 'vcruntime140_1.dll', 'LICENSE.txt'):
        copy_file(base / name, target / name)
    ignored = {'site-packages', '__pycache__', 'test', 'tests', 'idlelib', 'tkinter', 'ensurepip', 'turtledemo'}
    for folder in ('Lib', 'DLLs'):
        for path in (base / folder).rglob('*'):
            relative = path.relative_to(base)
            if path.is_file() and not ignored.intersection(relative.parts) and path.suffix != '.pyc':
                copy_file(path, target / relative)
    pending = [name for name in RUNTIME_PACKAGES if name != 'PyQtWebEngine']
    seen = set()
    while pending:
        dist = metadata.distribution(pending.pop())
        name = dist.metadata['Name']
        if name in seen:
            continue
        seen.add(name)
        for file in dist.files or ():
            source = Path(dist.locate_file(file))
            if source.is_file() and '..' not in file.parts and source.suffix != '.pyc' and '__pycache__' not in file.parts:
                copy_file(source, target / 'Lib/site-packages' / file)
        for requirement in dist.requires or ():
            req = Requirement(requirement)
            if req.marker is None or req.marker.evaluate({'extra': ''}):
                pending.append(req.name)
    version = f'{sys.version_info.major}{sys.version_info.minor}'
    (target / f'python{version}._pth').write_text('Lib\nDLLs\nLib/site-packages\nbridge\nimport site\n', encoding='utf-8')
    for path in (ROOT / 'flasher_cli').glob('*.py'):
        copy_file(path, target / 'bridge/flasher_cli' / path.name)
    for name in ('__init__.py', 'can_support.py', 'output_files.py'):
        copy_file(ROOT / 'gktuner' / name, target / 'bridge/gktuner' / name)
    copy_file(ROOT / 'packaging/flasher_entry.py', target / 'bridge/flasher_entry.py')


def stage_licenses_and_sources():
    from packaging.requirements import Requirement
    pending, distributions = [*RUNTIME_PACKAGES, 'asammdf', 'lxml'], {}
    while pending:
        dist = metadata.distribution(pending.pop())
        name = dist.metadata['Name']
        if name in distributions:
            continue
        distributions[name] = dist
        for value in dist.requires or ():
            req = Requirement(value)
            if req.marker is None or req.marker.evaluate({'extra': ''}):
                pending.append(req.name)
    lines = [f'{name}=={dist.version}' for name, dist in sorted(distributions.items())]
    (STAGE / 'runtime-requirements.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    notices = [
        'GK Tuner test distribution - third-party notices',
        'GKFlasher and GKBus include GNU GPL v3 licensed code; their original license is included.',
        'PyQt5 and PyQtWebEngine are GPL v3 builds. Qt and Chromium include additional licenses.',
        'asammdf is LGPL v3 or later. Upstream source is available at https://github.com/danielhrisca/asammdf.',
        'Bundled components remain subject to their respective copyright and license terms.',
        'GKFlasher sources are installed in the GKFlasher folder; app/build/dependency sources are also in the separately distributed Sources.zip. Runtime versions are in runtime-requirements.txt.',
        'Upstream source archives for the bundled Qt/PyQt components:',
        'https://www.riverbankcomputing.com/software/pyqt/download',
        'https://download.qt.io/archive/qt/5.15/5.15.2/submodules/',
        'Other component versions and upstream URLs are recorded in their METADATA files below.',
        '',
    ]
    license_root = STAGE / 'licenses'
    license_root.mkdir(parents=True, exist_ok=True)
    copy_file(STAGE / 'backends' / 'GKFlasher' / 'LICENSE', license_root / 'GKFlasher-GPL-3.0.txt')
    for name, dist in distributions.items():
        folder = license_root / name
        folder.mkdir(exist_ok=True)
        (folder / 'METADATA.txt').write_text(dist.read_text('METADATA') or str(dist.metadata), encoding='utf-8')
        for file in dist.files or ():
            if any(token in file.name.lower() for token in ('license', 'copying', 'copyright', 'notice')):
                source = Path(dist.locate_file(file))
                if source.is_file() and source.suffix.lower() not in ('.pyc', '.pyd', '.dll', '.exe'):
                    copy_file(source, folder / str(file).replace('../', '').replace('..\\', ''))
    (license_root / 'THIRD-PARTY-NOTICES.txt').write_text('\n'.join(notices), encoding='utf-8')
    with zipfile.ZipFile(STAGE / 'SOURCES.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
        for folder in ('gktuner', 'flasher_cli', 'tools', 'tests', 'packaging'):
            for source in (ROOT / folder).rglob('*'):
                if source.is_file() and '__pycache__' not in source.parts and source.suffix != '.pyc':
                    bundle.write(source, source.relative_to(ROOT).as_posix())
        for name in ('pyproject.toml', 'requirements.txt', 'requirements-build.txt', 'README.md', 'COMPATIBILITY.md', 'VALIDATION.md', 'CHANGELOG.md', 'AGENTS.md'):
            bundle.write(ROOT / name, name)
        for source in (STAGE / 'backends').rglob('*'):
            if source.is_file():
                bundle.write(source, source.relative_to(STAGE).as_posix())
        # Include the installed Python dependency sources, including local GKBus changes.
        for name, dist in distributions.items():
            for file in dist.files or ():
                source = Path(dist.locate_file(file))
                if source.is_file() and source.suffix in ('.py', '.sip', '.h', '.c') and '..' not in file.parts:
                    bundle.write(source, 'dependencies/' + name + '/' + file.as_posix())
        bundle.writestr('BUILDING.txt', 'Install runtime-requirements.txt and requirements-build.txt using Python 3.11 x64.\nRun python -m tools.build_release with --flasher and --logger pointing at the included backends.\nInno Setup 6 is needed for --iscc. See packaging/README.md.\n')
        bundle.write(STAGE / 'runtime-requirements.txt', 'runtime-requirements.txt')


def make_icon():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W
    app = W.QApplication.instance() or W.QApplication(['icon-build'])
    icon = G.QIcon(str(ROOT / 'gktuner' / 'assets' / 'gktuner.svg'))
    payloads = []
    for size in (16, 24, 32, 48, 64, 128, 256):
        buffer = C.QBuffer()
        buffer.open(C.QIODevice.WriteOnly)
        assert icon.pixmap(size, size).save(buffer, 'PNG')
        payloads.append((size, bytes(buffer.data())))
    offset = 6 + 16 * len(payloads)
    entries = []
    for size, data in payloads:
        entries.append(struct.pack('<BBBBHHII', size % 256, size % 256, 0, 0, 1, 32, len(data), offset))
        offset += len(data)
    (ROOT / 'gktuner' / 'assets' / 'gktuner.ico').write_bytes(struct.pack('<HHH', 0, 1, len(payloads)) + b''.join(entries) + b''.join(data for _, data in payloads))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--flasher', type=Path, default=ROOT.parent / 'GKFlasher-1.99 STOCK')
    parser.add_argument('--logger', type=Path, default=ROOT.parent / 'ECU Reverse Engineering/ca663056 CCP/Logger')
    parser.add_argument('--iscc', type=Path, default=ROOT / '.build-tools/Inno Setup 6/ISCC.exe')
    parser.add_argument('--stage-only', action='store_true')
    parser.add_argument('--app-only', action='store_true', help='Build the app for smoke checks before packaging')
    args = parser.parse_args()
    from gktuner import __version__
    validate_changelog(__version__)
    if STAGE.exists():
        # Only this fixed build directory is recreated, never a source/input path.
        assert STAGE.resolve().is_relative_to(ROOT / 'build')
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    make_icon()
    stage_backends(args.flasher.resolve(), args.logger.resolve())
    stage_catalog()
    stage_licenses_and_sources()
    version = tuple(int(part) for part in __version__.split('.')) + (0,)
    (STAGE / 'version-info.txt').write_text(f'''VSVersionInfo(ffi=FixedFileInfo(filevers={version}, prodvers={version}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)), kids=[StringFileInfo([StringTable('040904B0', [StringStruct('CompanyName', 'OpenGK'), StringStruct('FileDescription', 'GK Tuner'), StringStruct('FileVersion', '{__version__}'), StringStruct('InternalName', 'GKTuner'), StringStruct('OriginalFilename', 'GK Tuner.exe'), StringStruct('ProductName', 'GK Tuner'), StringStruct('ProductVersion', '{__version__}')])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])''', encoding='utf-8')
    manifest = {p.relative_to(STAGE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (STAGE / 'backends').rglob('*') if p.is_file()}
    (STAGE / 'backend-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    if args.stage_only:
        print('Staged explicit backend sources, assets, licenses, source archive and icon.')
        return
    build_root = ROOT / 'build' / 'desktop'
    release = ROOT / 'release' / __version__
    release.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    tool_path = ROOT / '.build-tools' / 'python'
    if tool_path.is_dir():
        env['PYTHONPATH'] = str(tool_path)
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--distpath', str(build_root), '--workpath', str(ROOT / 'build' / 'pyinstaller'), str(ROOT / 'packaging' / 'GKTuner.spec')], cwd=ROOT, env=env, check=True)
    obsolete = build_root / 'GKFlasher'
    if obsolete.exists():
        assert obsolete.resolve().is_relative_to(ROOT / 'build')
        shutil.rmtree(obsolete)
    # The selected backend stays ordinary Python source, never a frozen GKFlasher EXE.
    shutil.copytree(STAGE / 'backends/GKFlasher', build_root / 'GK Tuner/GKFlasher')
    stage_python_runtime(build_root / 'GK Tuner/Python')
    copy_file(ROOT / 'CHANGELOG.md', build_root / 'GK Tuner' / 'CHANGELOG.md')
    if args.app_only:
        print('Desktop app ready for smoke checks:', build_root)
        return
    subprocess.run([str(args.iscc), '/Qp', '/DAppVersion=' + __version__, '/DBuildRoot=' + str(build_root), '/DReleaseDir=' + str(release), str(ROOT / 'packaging' / 'installer.iss')], check=True)
    shutil.make_archive(str(release / f'GK-Tuner-{__version__}-Portable-x64'), 'zip', build_root, 'GK Tuner')
    copy_file(ROOT / 'packaging' / 'TESTER-README.txt', release / 'READ-ME-FIRST.txt')
    copy_file(ROOT / 'CHANGELOG.md', release / 'CHANGELOG.md')
    copy_file(STAGE / 'SOURCES.zip', release / f'GK-Tuner-{__version__}-Sources.zip')
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name for p in sorted(release.iterdir()) if p.is_file() and p.name != 'SHA256SUMS.txt']
    (release / 'SHA256SUMS.txt').write_text('\n'.join(hashes) + '\n', encoding='utf-8')
    print('Release ready:', release)


if __name__ == '__main__':
    main()
