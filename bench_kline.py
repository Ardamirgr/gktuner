"""Explicit, bounded bench-only ADX connect/read/disconnect check."""
import argparse
import hashlib
import json
import threading
import time
from pathlib import Path
import serial
from gktuner.kline import Profile, Runner, KLineSession


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', required=True)
    parser.add_argument('--adx', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--cycles', type=int, default=5)
    parser.add_argument('--confirm-bench', action='store_true', required=True)
    parser.add_argument('--session', action='store_true', help='Exercise the actual threaded CSV recording path')
    parser.add_argument('--trace-session', action='store_true', help='Record serial I/O while exercising the threaded recorder')
    parser.add_argument('--verify-checksum', action='store_true', help='Validate received frame checksums')
    parser.add_argument('--mode', choices=('record', 'monitor'), default='record', help='Threaded CSV or live-monitor acquisition')
    args = parser.parse_args()
    if not 1 <= args.cycles <= 200: parser.error('Choose 1-200 monitor cycles.')
    profile = Profile(args.adx)
    steps = profile.plan()
    allowed_bauds = set(profile.logging_bauds(steps))
    fingerprint = hashlib.sha256(profile.path.read_bytes()).hexdigest()
    wire_allowed = {'8111f120a3', '8111f18104', '8311f11081051b', '8211f12101a6', '8111f18205'}
    # The harness is limited to this definition's diagnostic session and reads.
    allowed = {'8111f120', '01', '00', '8111f181', '8311f1108105', '8211f12101', '8111f18205'}
    if any(n.tag == 'ADXCSENDCOMMAND' and n.findtext('bytestring', '').lower() not in allowed
           for phase in steps.values() for n in phase):
        parser.error('Bench harness permits only the reviewed SIMK43 logging commands.')
    if args.session:
        from unittest.mock import patch
        events = []
        stamp = time.perf_counter()
        factory = serial.Serial
        def traced_serial(*values, **options):
            raw = factory(*values, **options)
            read, write = raw.read, raw.write
            def trace_read(count):
                data = read(count)
                if data and args.trace_session: events.append({'ms':(time.perf_counter()-stamp)*1000,'kind':'read','baud':raw.baudrate,'hex':data.hex()})
                return data
            def trace_write(data):
                if raw.baudrate not in allowed_bauds: raise RuntimeError('Baud rate is not declared by the ADX')
                if data.hex() not in wire_allowed: raise RuntimeError('Command is outside the reviewed ADX logging exchange')
                if args.trace_session: events.append({'ms':(time.perf_counter()-stamp)*1000,'kind':'write','baud':raw.baudrate,'hex':data.hex()})
                return write(data)
            raw.read, raw.write = trace_read, trace_write
            return raw
        output = args.report.with_suffix('.csv')
        args.report.parent.mkdir(parents=True, exist_ok=True)
        session = KLineSession(profile)
        with patch.object(serial, 'Serial', side_effect=traced_serial):
            session.start([c.id for c in profile.channels if not c.reason], args.port,
                          output if args.mode == 'record' else None, verify_sum=args.verify_checksum, mode=args.mode)
            deadline = time.monotonic() + min(60, 5 + args.cycles*.5)
            while time.monotonic() < deadline and session.snapshot()['state'] not in ('error', 'stopped'):
                if session.snapshot()['count'] >= args.cycles: break
                time.sleep(.02)
            session.stop()
            session.thread.join(5)
        result = session.snapshot()
        rows = session.samples(0)['rows']
        if len(rows) > 1:
            result['sample_rate_hz'] = (len(rows)-1)/(rows[-1]['t_s']-rows[0]['t_s'])
            result['max_sample_gap_ms'] = max(b['t_s']-a['t_s'] for a,b in zip(rows,rows[1:]))*1000
        result['port'], result['adx'] = args.port, str(profile.path)
        result['adx_sha256'] = fingerprint
        result['thread_stopped'] = not session.thread.is_alive()
        if session.count < args.cycles and not result['error']: result['error']='Capture stopped before requested sample count'
        args.report.write_text(json.dumps(dict(result, events=events), indent=2))
        print(json.dumps(result))
        return bool(result['error'] or not result['thread_stopped'])
    started = time.perf_counter()
    events, rows = [], []
    def event(kind, **values):
        events.append({'ms': round((time.perf_counter()-started)*1000, 3), 'kind': kind, **values})
    class Port:
        def __init__(self):
            self.raw = serial.Serial(args.port, baudrate=profile.baud, timeout=.025, write_timeout=2)
            event('open', port=args.port, baud=self.raw.baudrate, dtr=self.raw.dtr, rts=self.raw.rts)
        @property
        def dtr(self): return self.raw.dtr
        @dtr.setter
        def dtr(self, value): self.raw.dtr=value; event('dtr', value=value)
        @property
        def rts(self): return self.raw.rts
        @rts.setter
        def rts(self, value): self.raw.rts=value; event('rts', value=value)
        @property
        def break_condition(self): return self.raw.break_condition
        @break_condition.setter
        def break_condition(self, value): self.raw.break_condition=value; event('break', active=value)
        def reset_input_buffer(self): self.raw.reset_input_buffer(); event('clear-input')
        @property
        def baudrate(self): return self.raw.baudrate
        @baudrate.setter
        def baudrate(self, value):
            event('baud-start', baud=value); self.raw.baudrate=value; event('baud-end', baud=value)
        def write(self, data):
            if self.baudrate not in allowed_bauds: raise RuntimeError('Baud rate is not declared by the ADX')
            if data.hex() not in wire_allowed: raise RuntimeError('Command is outside the reviewed ADX logging exchange')
            event('write', hex=data.hex(), baud=self.baudrate)
            return self.raw.write(data)
        def read(self, count):
            data=self.raw.read(count)
            if data: event('read', hex=data.hex(), baud=self.baudrate)
            return data
        def flush(self):
            self.raw.flush(); event('flush', baud=self.baudrate)
    port, runner, failure = None, None, ''
    try:
        port = Port()
        runner = Runner(profile, port, threading.Event(), lambda row: rows.append({'ms':round((time.perf_counter()-started)*1000,3), **row}),
                        [c for c in profile.channels if not c.reason], verify_sum=args.verify_checksum)
        event('connect-start')
        runner.connect()
        event('connected')
        for iteration in range(args.cycles):
            event('monitor', cycle=iteration)
            runner.execute(steps['monitor'])
        event('completed', samples=len(rows))
    except Exception as exc:
        failure = str(exc); event('error', message=failure)
    finally:
        if runner:
            try:
                runner.disconnect()
                event('disconnected')
            except Exception as exc:
                failure = failure or f'Disconnect failed: {exc}'
                event('disconnect-error', message=str(exc))
        if port:
            port.raw.break_condition=False
            port.raw.close()
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps({'port':args.port,'adx':str(profile.path),'adx_sha256':fingerprint,'error':failure,'samples':len(rows),'events':events,'rows':rows}, indent=2))
    print(json.dumps({'error':failure,'samples':len(rows),'report':str(args.report), 'events':events[-8:]}))
    return bool(failure)

if __name__ == '__main__': raise SystemExit(main())
