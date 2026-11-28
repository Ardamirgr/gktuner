"""Explicit hardware check of the real CCP dashboard; no flash operations."""
import argparse
import csv
import json
import os
from pathlib import Path
import tempfile
import time
from unittest.mock import patch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--channel', required=True)
    parser.add_argument('--seconds', type=float, default=3)
    parser.add_argument('--bitrate', type=int, default=500000)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 30: parser.error('Choose 1 to 30 seconds per mode.')
    os.environ['QT_QPA_PLATFORM'] = 'windows'
    from gktuner.runtime import desktop_settings
    prefs = json.loads(desktop_settings().value('ccp_dashboard', '{}'))
    names = prefs.get('selected') or ['RPM', 'TCO', 'LOAD_FINAL']
    prefs['connection'] = {'can_interface': 'gs_usb', 'channel': args.channel, 'bitrate': args.bitrate, 'rate': 1}
    from gktuner.app import MainWindow
    from gktuner.capture_files import CaptureDetails
    from PyQt5 import QtCore as C, QtWidgets as W, QtTest as T
    app = W.QApplication(['canable-dashboard-bench'])
    app.setStyle('Fusion')
    results = []
    with tempfile.TemporaryDirectory(prefix='gktuner-canable-') as temporary:
        folder = Path(temporary)
        os.environ['GKTUNER_DATA_DIR'] = str(folder)
        settings = C.QSettings(str(folder/'settings.ini'), C.QSettings.IniFormat)
        settings.setValue('ccp_dashboard', json.dumps(prefs))
        settings.setValue('folder_logs', str(folder/'Logs'))
        window = MainWindow(settings)
        window.setAttribute(C.Qt.WA_DontShowOnScreen)
        window.show()
        window.stack.setCurrentIndex(1)
        page = window.ccp_dashboard.page

        def js(expression):
            values = []; loop = C.QEventLoop()
            page.runJavaScript(expression, lambda result: (values.append(result), loop.quit()))
            C.QTimer.singleShot(3000, loop.quit)
            loop.exec_()
            if not values: raise RuntimeError('Dashboard callback timed out.')
            return values[0]

        def wait_for(expression, timeout=15):
            deadline = time.monotonic()+timeout
            while time.monotonic() < deadline:
                if js(expression): return
                T.QTest.qWait(50)
            notice = js("$('notice').textContent")
            raise RuntimeError(f'Dashboard timed out: {expression}; {notice}')

        try:
            wait_for("typeof nativeReady!=='undefined' && nativeReady && !state.switching")
            for mode in ('monitor', 'record'):
                target = folder/f'{mode}.csv'
                with patch.object(W.QFileDialog, 'getSaveFileName', return_value=(str(target), 'CSV')), patch.object(CaptureDetails, 'exec_', return_value=W.QDialog.Rejected):
                    js(f'state.sessionMode={json.dumps(mode)};startCapture()')
                    wait_for("state.status==='recording' && state.rows.length>=10")
                    T.QTest.qWait(round(args.seconds*1000))
                    js("api('/api/stop',{}).then(updateStatus)")
                    wait_for("state.status==='stopped'")
                    if mode == 'record': wait_for('state.logPath==='+json.dumps(str(target.resolve())))
                    snapshot = window.session.snapshot()
                    rows = window.session.samples(0)['rows']
                    hz = (len(rows)-1)/(rows[-1]['t_s']-rows[0]['t_s']) if len(rows)>1 else 0
                    csv_rows = None
                    if mode == 'record':
                        with target.open(newline='') as stream: csv_rows = sum(1 for _ in csv.DictReader(stream))
                    result = {'mode': mode, 'samples': snapshot['count'], 'hz': round(hz, 2),
                              'incomplete': snapshot['incomplete'], 'error': snapshot['error'],
                              'csv_rows': csv_rows, 'thread_alive': window.session.thread.is_alive()}
                    assert result['samples'] > 100 and not result['error'] and not result['thread_alive'], result
                    assert csv_rows is None or csv_rows == result['samples'], result
                    results.append(result)
                    print(json.dumps(result), flush=True)
        finally:
            if window.session and window.session.thread and window.session.thread.is_alive():
                window.session.stop(); window.session.thread.join(5)
            window.hide(); window.deleteLater(); app.sendPostedEvents(None, C.QEvent.DeferredDelete)
    report = {'channel': args.channel, 'bitrate': args.bitrate, 'signals': names, 'tests': results}
    output = Path('artifacts/canable-dashboard-bench.json')
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2))


if __name__ == '__main__': main()
