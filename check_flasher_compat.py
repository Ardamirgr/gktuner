"""Check an actual GKFlasher source API with hardware and ECU writes blocked."""
import argparse
import inspect
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch


def run(source, bridge=None):
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(bridge or root))
    if bridge:
        # Resolve this before inserting the selected source folder, proving the
        # dependency is supplied by the installed private runtime itself.
        import isotp
        assert isotp.__version__ == '2.0.7'
    os.environ['GKFLASHER_SOURCE'] = str(source)
    os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    from PyQt5 import QtWidgets as W
    from flasher_cli.backend import load_backend
    from flasher_cli.main import HANDLERS, BSL, Interaction, operate, command, native_cli
    from flasher_cli.device_adapter import selected_device
    app = W.QApplication.instance() or W.QApplication(['flasher-compat-check'])
    backend = load_backend()
    checks = []
    # Fail closed if a check accidentally falls through to real hardware.
    with patch('serial.Serial', side_effect=AssertionError('Real serial access forbidden')), patch('can.Bus', side_effect=AssertionError('Real CAN access forbidden')):
        assert command('catalog', {})['ecus']
        assert backend.BUS_NAMES[backend.Bus.KLINE] == 'K-Line'
        checks.append('real source loading and catalog')
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            data = bytearray(0x20000)
            data[0xFEFE:0xFF00] = b'OK'
            data[0x3EF4:0x3EF6] = b'\xff\xff'
            data[0x3EF6] = 1
            data[0x3EF8:0x3EFB] = (0x200).to_bytes(3, 'little')
            data[0x3EFC:0x3EFF] = (0x20f).to_bytes(3, 'little')
            data[0x3FE4:0x3FE6] = (0x1234).to_bytes(2, 'little')
            data[0x200:0x210] = bytes(range(16))
            checksum_source = folder / 'checksum.bin'
            checksum_source.write_bytes(data)
            preview = command('checksum-preview', {'input': str(checksum_source)})
            assert preview['segments'] and checksum_source.read_bytes() == data
            raw, encoded, decoded = folder / 'original.bin', folder / 'encoded.sie', folder / 'decoded.bin'
            raw.write_bytes(bytes(range(256)) * 2)
            command('convert', dict(operation='BIN to SIE', input=str(raw), output=str(encoded)))
            command('convert', dict(operation='SIE to BIN', input=str(encoded), output=str(decoded)))
            assert decoded.read_bytes() == raw.read_bytes()
        assert command('resource-check', {})['resources']
        checks.append('real checksum preview, BIN/SIE round trip and recovery resources')
        for operation, method in HANDLERS.items():
            inspect.signature(getattr(backend.Ui, method)).bind(None, progress_callback=None, log_callback=None)
            with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(backend.Ui, method) as handler:
                operate({'operation': operation, 'protocol': 'kline', 'interface': 'COM5'}, Interaction())
                handler.assert_called_once()
        checks.append(f'all {len(HANDLERS)} operation dispatch signatures')

        # Exercise real initialization and real read/write GUI wrappers. Only
        # the memory-transfer calls and physical transport are replaced.
        class ECU:
            def __init__(self, bus=None, **kwargs):
                self.bus = bus

            def set_bus(self, bus): self.bus = bus
            def get_name(self): return 'SIMK43 test ECU'
            def get_eeprom_size_bytes(self): return 524288
            def set_desired_baudrate(self, value): self.desired = value
            def get_desired_baudrate(self): return self.desired
            def get_region(self, name): return NS(read=NS(address=0x10000, size=0x10000), write=NS(address=0x10000, size=0x10000))

        for speed in (-1, *backend.BAUDRATES):
            for operation, method in (('Read calibration', 'gui_read_eeprom'), ('Read program', 'gui_read_eeprom'), ('Read full binary', 'gui_read_eeprom'), ('Flash calibration', 'gui_flash_eeprom'), ('Flash program', 'gui_flash_eeprom'), ('Flash full binary', 'gui_flash_eeprom')):
                channel = Mock()
                protocol = Mock()
                protocol.execute.return_value.get_data.return_value = bytes(6)
                protocol.transport = NS(channel=channel, set_timeout=Mock())
                with patch('flasher_cli.backend.load_backend', return_value=backend), patch('gkbus.device.serial.SerialKLineDevice.kline', return_value=channel), patch.object(backend, 'Kwp2000OverKLineTransport', return_value=protocol.transport), patch.object(backend.kwp2000, 'Kwp2000Protocol', return_value=protocol), patch.object(backend, 'identify_ecu', side_effect=lambda bus: ECU(bus)), patch.object(backend, 'ECU', ECU), patch.object(backend, 'enable_security_access'), patch.object(backend.Ui, method) as transfer:
                    operate({'operation': operation, 'protocol': 'kline', 'interface': 'COM5', 'speed': speed, 'input': 'input.bin', 'output': 'output.bin'}, Interaction())
                    transfer.assert_called_once()
                    channel.open.assert_called_once()
                    protocol.init.assert_called_once()
                    expected = backend.BAUDRATES.get(speed, 10400)
                    ecu = transfer.call_args.args[0]
                    assert ecu.desired.baudrate == expected
                    assert ecu.desired.index == (None if expected == 10400 else speed)
                    if expected == 10400:
                        channel.set_baudrate.assert_not_called()
                    else:
                        channel.set_baudrate.assert_called_with(expected)
                    assert protocol.close.called
        checks.append('K-line real read/write wrappers at every session speed')

        from gkbus.device import PythonCanDevice, Bus
        for driver, channel_name in (('pcan', 'PCAN_USBBUS1'), ('vector', '1'), ('gs_usb', '0'), ('slcan', 'COM7')):
            device, bus = selected_device(backend, dict(protocol='canbus', interface=channel_name, can_backend=driver, can_bitrate=250000, serial_baud=230400))
            assert isinstance(device, PythonCanDevice) and bus == Bus.CANBUS
            channel = device.canbus(500000)
            assert channel.bitrate == 250000 and not channel.is_open()
            kwargs = channel._backend.bus_kwargs(channel_name)
            assert kwargs['channel'] == (int(channel_name) if driver in ('vector', 'gs_usb') else channel_name)
            if driver == 'slcan': assert kwargs['tty_baudrate'] == 230400
            device.close()
        checks.append('PCAN/Vector/GS-USB/SLCAN channel and bitrate options without opening devices')

        discovered = NS(port='COM5', description=lambda: 'test KKL')
        with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(backend, 'discover', return_value=[discovered]):
            assert command('interfaces', {'protocol': 'kline'})['ports'][0]['port'] == 'COM5'
        checks.append('new K-line device discovery forwarding')

        for operation in BSL:
            with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(backend.bsl, 'execute_bsl') as bsl:
                operate(dict(operation=operation, bsl_size='80000', bsl_file='test.bin', bsl_layout='bottom'), Interaction())
                assert bsl.call_args.args[0][:2] == ['57600', BSL[operation]]
        checks.append('all BSL dispatches with hardware entry mocked')

        import gkflasher as cli
        args = NS(correct_checksum=False, bin_to_sie=False, sie_to_bin=False)
        device, bus = Mock(), Mock()
        with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(cli, 'load_arguments', return_value=({'protocol': 'kline', 'kline': {}}, args)), patch.object(cli, 'initialize_bus', return_value=(device, bus)), patch.object(cli, 'main') as main:
            native_cli()
            main.assert_called_once_with(bus, args)
            bus.close.assert_called_once()
            device.close.assert_called_once()
        checks.append('native CLI device/protocol tuple and cleanup')

        for operation, target in (('Read address range', 'read'), ('MTOS', 'mtos'), ('KWP logger', 'log')):
            import flasher.mtos, flasher.logging
            ecu = ECU(Mock())
            signature = inspect.signature(flasher.mtos.mtos_handler)
            def initialize(controller, callback):
                controller.bus = ecu.bus
                return ecu
            with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(backend.Ui, 'initialize_ecu', autospec=True, side_effect=initialize), patch.object(backend.Ui, 'gui_read_eeprom') as read, patch.object(flasher.mtos, 'mtos_handler') as mtos, patch.object(flasher.logging, 'logger') as logger:
                mtos.__signature__ = signature
                operate(dict(operation=operation, interface='COM5', address_start='10000', address_stop='100FF', output='output.bin', mtos_file='mtos.bin', mtos_key='1234', mtos_mode='dump', mtos_address='12300', mtos_length='40'), Interaction())
                {'read': read, 'mtos': mtos, 'log': logger}[target].assert_called_once()
                if target == 'mtos':
                    assert mtos.call_args.args[1] == 0x1234
                    assert mtos.call_args.kwargs['mode'] == 'dump'
                    assert mtos.call_args.kwargs['address'] == 0x12300
                assert ecu.bus.close.called
        checks.append('address-range, MTOS and KWP logger argument forwarding')

        interaction = Interaction()
        interaction.ask = Mock(return_value={'accepted': True, 'value': '123456'})
        with patch('flasher_cli.backend.load_backend', return_value=backend):
            operate({'operation': 'VIN to PIN calculator'}, interaction)
        interaction.ask.assert_called_once()
        checks.append('real VIN-to-PIN prompt and continuation')

        for failure in (ValueError('test transfer failure'), KeyboardInterrupt()):
            channel, protocol = Mock(), Mock()
            protocol.execute.return_value.get_data.return_value = bytes(6)
            protocol.transport = NS(channel=channel, set_timeout=Mock())
            with patch('flasher_cli.backend.load_backend', return_value=backend), patch('gkbus.device.serial.SerialKLineDevice.kline', return_value=channel), patch.object(backend, 'Kwp2000OverKLineTransport', return_value=protocol.transport), patch.object(backend.kwp2000, 'Kwp2000Protocol', return_value=protocol), patch.object(backend, 'identify_ecu', side_effect=lambda bus: ECU(bus)), patch.object(backend, 'enable_security_access'), patch.object(backend.Ui, 'gui_read_eeprom', side_effect=failure):
                try:
                    operate(dict(operation='Read calibration', protocol='kline', interface='COM5', output='output.bin'), Interaction())
                except type(failure):
                    pass
                else:
                    raise AssertionError('Failed/cancelled transfer reported success')
                assert protocol.close.called
        checks.append('transfer failure and cancellation close the bus')

        from gkbus.device import PythonCanDevice
        for driver, port in (('pcan', 'PCAN_USBBUS1'), ('vector', '0'), ('slcan', 'COM7'), ('gs_usb', '0')):
            channel, protocol = Mock(), Mock()
            protocol.execute.return_value.get_data.return_value = bytes(6)
            protocol.transport = NS(channel=channel, set_timeout=Mock())
            with patch('flasher_cli.backend.load_backend', return_value=backend), patch.object(PythonCanDevice, 'canbus', return_value=channel) as canbus, patch.object(PythonCanDevice, 'close') as close, patch.object(backend, 'Kwp2000OverCanTransport', return_value=protocol.transport), patch.object(backend.kwp2000, 'Kwp2000Protocol', return_value=protocol), patch.object(backend, 'identify_ecu', side_effect=lambda bus: ECU(bus)), patch.object(backend, 'enable_security_access'), patch.object(backend.Ui, 'gui_read_eeprom') as read:
                operate(dict(operation='Read calibration', protocol='canbus', interface=port, can_backend=driver, can_bitrate=250000, output='output.bin'), Interaction())
                canbus.assert_called_once_with(bitrate=250000, filters=None)
                read.assert_called_once()
                channel.open.assert_called_once()
                assert close.called and protocol.close.called
        checks.append('real CAN initialization and read wrapper for all four driver choices')
        with patch('flasher_cli.backend.load_backend', return_value=backend):
            try:
                operate({'operation': 'Read calibration', 'protocol': 'kline', 'interface': ''}, Interaction())
            except RuntimeError as exc:
                assert 'initialize' in str(exc)
            else:
                raise AssertionError('Failed initialization reported success')
        checks.append('initialization failure reported to caller')

    return {'passed': True, 'source': str(source), 'hardware_connections': 0, 'checks': checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--bridge', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        os.environ['GKTUNER_DATA_DIR'] = folder
        result = run(args.source.resolve(), args.bridge)
    args.report.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()

