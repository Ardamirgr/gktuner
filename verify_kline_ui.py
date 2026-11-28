"""Shared ADX/CCP dashboard checks; hardware requires explicit --bench-port."""
import argparse
import csv
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ['QT_QPA_PLATFORM']='windows'
from gktuner.app import MainWindow
from gktuner.kline import KLineSession
from PyQt5 import QtCore as C, QtWidgets as W, QtTest as T


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bench-port')
    parser.add_argument('--adx',type=Path)
    args=parser.parse_args()
    if args.bench_port and not args.adx: parser.error('Specify the exact ADX for a hardware check.')
    app=W.QApplication(['kline-dashboard-check']); app.setStyle('Fusion')
    with tempfile.TemporaryDirectory() as temporary:
        folder=Path(temporary)
        if args.adx:
            adx=args.adx.resolve()
        else:
            from tests.test_kline import PROFILE
            adx=folder/'logger.adx'
            adx.write_text(PROFILE.replace('<ADXVALUE id="RPM"','<ADXVALUE id="RPM"')
                .replace('</ADXFORMAT>','<ADXVALUE id="TPS" title="Throttle position"><sizeinbits>8</sizeinbits><MATH equation="X"/></ADXVALUE><ADXVALUE id="BAD" title="Unsupported"><sizeinbits>7</sizeinbits></ADXVALUE></ADXFORMAT>'))
        settings=C.QSettings(str(folder/'settings.ini'),C.QSettings.IniFormat)
        settings.setValue('kline_interface',args.bench_port or 'COM5')
        window=MainWindow(settings)
        errors=[];window.error=lambda e:errors.append(str(e))
        window.setAttribute(C.Qt.WA_DontShowOnScreen)
        assert window.load_adx_path(adx)
        window.resize(1366,768);window.show()
        dashboard=window.ccp_dashboard;page=dashboard.page
        console=[];page.javaScriptConsoleMessage=lambda level,message,line,source:console.append(f'{line}: {message}')
        def js(expression):
            result=[];loop=C.QEventLoop()
            page.runJavaScript(expression,lambda value:(result.append(value),loop.quit()))
            C.QTimer.singleShot(4000,loop.quit);loop.exec_()
            assert result,'JavaScript callback timeout'
            return result[0]
        def wait_for(expression, timeout=10000):
            deadline=C.QDeadlineTimer(timeout)
            while not deadline.hasExpired():
                if js(expression): return
                T.QTest.qWait(30)
            raise AssertionError((expression,js("$('notice').textContent"),console))
        def click(selector):
            point=js("(()=>{const r=document.querySelector("+json.dumps(selector)+").getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,w:innerWidth,h:innerHeight}})()")
            location=C.QPoint(round(point['x']*dashboard.view.width()/point['w']),round(point['y']*dashboard.view.height()/point['h']))
            T.QTest.mouseClick(dashboard.view.focusProxy(),C.Qt.LeftButton,pos=location)
            T.QTest.qWait(30)
        wait_for("typeof nativeReady!=='undefined'&&nativeReady&&!state.switching&&isKline()")
        assert window.logging_pages.currentWidget() is dashboard
        assert js("$('can-settings').hidden&&!$('kline-settings').hidden")
        assert js("$('logger-title').textContent")=='K-line Logger'
        assert js("$('capacity-title').textContent")=='ADX channels'
        assert js("$('adx-path').title")==str(adx)
        assert js("$('kline_port').value")==args.bench_port or js("$('kline_port').value")=='COM5'
        assert js("$('kline_port').tagName==='SELECT' && !$('kline-baud') && !$('serial-ports')")
        assert js("Array.from(document.querySelectorAll('.signal-item.unsupported input')).every(e=>e.disabled)")
        assert js("label('TPS')") not in ('Legacy TPS angle alias - coolant address','TPS')
        # The same values must survive CSV round trips in either transport.
        assert js("parseCSV('ADX_LOG_VERSION,t_s,TPS,COOLANTTEMP\\n1,0,15,80').rows[0].TPS")==15
        if not args.bench_port:
            def fake_start(session,names,port,output=None,verify_sum=False,overwrite=False,mode='record'):
                session.mode=mode;session.fields=['t_s']+names;session.output=str(output) if output else '';session.state='recording'
                session.rows.extend({'t_s':i*.1,**{n:(800+i if n=='RPM' else 15) for n in names}} for i in range(100))
                session.count=100
                if output:
                    with open(output,'w',newline='') as stream:
                        writer=csv.DictWriter(stream,fieldnames=['ADX_LOG_VERSION']+session.fields);writer.writeheader()
                        writer.writerows({'ADX_LOG_VERSION':1,**r} for r in session.rows)
            def fake_stop(session): session.state='stopped'
            start_patch=patch.object(KLineSession,'start',new=fake_start)
            stop_patch=patch.object(KLineSession,'stop',new=fake_stop)
        else:
            from contextlib import nullcontext
            import serial
            original_serial=serial.Serial
            wire_bauds=[]
            allowed_bauds=set(window.kline_profile.logging_bauds())
            def guarded_serial(*values,**options):
                raw=original_serial(*values,**options)
                write=raw.write
                def guarded_write(data):
                    if raw.baudrate not in allowed_bauds: raise RuntimeError('Baud rate is not declared by the ADX')
                    if data.hex() not in {'8111f120a3','8111f18104','8311f11081051b','8211f12101a6','8111f18205'}: raise RuntimeError('Unexpected bench command')
                    wire_bauds.append(raw.baudrate)
                    return write(data)
                raw.write=guarded_write
                return raw
            start_patch=patch.object(serial,'Serial',side_effect=guarded_serial)
            stop_patch=nullcontext()
        with start_patch,stop_patch:
            click('#mode-monitor')
            with patch.object(W.QFileDialog,'getSaveFileName') as picker:
                click('#capture-button')
                wait_for("state.status==='recording'&&state.rows.length>=5",20000)
                picker.assert_not_called()
            assert window.session.output==''
            assert window.session.mode=='monitor'
            assert js("!$('live-panel').hidden && $('download-button').hidden")
            assert js("$('kline_port').disabled&&$('open-adx').disabled")
            click('.chart-actions button');wait_for("!$('plot-modal').hidden")
            click('#modal-close')
            # Detach without stopping the session; the graphs remain live.
            window.toggle_log_window();T.QTest.qWait(100)
            assert window.log_viewer_window.isVisible()
            assert js("state.status==='recording'")
            window.log_viewer_window.close();window.stack.setCurrentIndex(1)
            click('#capture-button');wait_for("state.status==='stopped'",10000)
            assert not window.session.snapshot()['error'],window.session.snapshot()
            click('#mode-record')
            target=folder/'record.csv'
            from gktuner.capture_files import CaptureDetails
            from gktuner.log_files import csv_contents
            def fill_metadata(dialog):
                dialog.fields['vehicle'].setText('Native metadata check')
                dialog.notes.setPlainText('Saved log notes')
                return W.QDialog.Accepted
            with patch.object(W.QFileDialog,'getSaveFileName',return_value=(str(target),'CSV')) as picker, patch.object(CaptureDetails,'exec_',fill_metadata):
                click('#capture-button')
                wait_for("state.status==='recording'&&state.rows.length>=5",20000)
                picker.assert_not_called()
                click('#capture-button');wait_for("state.status==='stopped'",10000)
                wait_for("state.logPath==="+json.dumps(str(target.resolve())),10000)
            assert not window.session.snapshot()['error'],window.session.snapshot()
            assert target.is_file()
            assert csv_contents(target)[0].startswith('ADX_LOG_VERSION,t_s,')
            seen=[]
            def inspect_metadata(dialog):
                seen.append(dialog.fields['vehicle'].text())
                assert dialog.windowTitle()=='Log metadata'
                assert dialog.notes.isReadOnly()
                return W.QDialog.Rejected
            with patch.object(CaptureDetails,'exec_',inspect_metadata):
                click('#log-details')
                wait_for("!$('log-details').disabled")
                T.QTest.qWait(100)
            assert seen==['Native metadata check'],seen
            wait_for("document.querySelector('canvas')!==null")
            output=Path('artifacts');output.mkdir(exist_ok=True)
            for theme in ('Light','Dark'):
                window.theme_choice.setCurrentText(theme);window.apply_appearance(False)
                wait_for("document.documentElement.dataset.theme=== "+json.dumps(theme.lower()))
                T.QTest.qWait(150)
                window.grab().save(str(output/f'gk-tuner-kline-{theme.lower()}.png'))
            # Graph/channel preferences are isolated from CCP and survive return.
            js("state.graphs[0].colors.RPM='#a065d4';savePrefs()")
            T.QTest.qWait(100)
            key=window.ccp_dashboard.bridge.kline.preference_key()
            assert settings.contains(key)
            assert not settings.contains('ccp_dashboard')
            page_before=dashboard.page
            window.log_mode.setCurrentIndex(0)
            wait_for("!state.switching&&!isKline()")
            assert js("$('kline-settings').hidden&&!$('can-settings').hidden")
            assert js("parseCSV('ADX_LOG_VERSION,t_s,TPS,COOLANTTEMP\\n1,0,15,80').rows[0].TPS")==15
            window.log_mode.setCurrentIndex(1)
            wait_for("!state.switching&&isKline()")
            assert dashboard.page is page_before
            assert js("state.graphs[0].colors.RPM")=='#a065d4'
            # Laptop sizes and supported UI scales retain the same controls.
            for scale in (75,100,150,200):
                window.ui_scale.setValue(scale);window.apply_appearance(False);T.QTest.qWait(100)
                assert abs(dashboard.view.zoomFactor()-scale/100)<.001
                assert js("!$('kline-settings').hidden && $('mode-monitor').getBoundingClientRect().width>0")
        assert not errors,errors
        assert not console,console
        result={'passed':True,'transport':'K-line','hardware':bool(args.bench_port),'adx':str(adx),
                'channels':len(window.kline_profile.channels),
                'checks':['shared dashboard','ADX names and unsupported channels','serial settings','live monitor without CSV','CSV record','stop/disconnect','separate window','trace settings','light/dark themes','scaling','independent preferences','CCP round trips','ADX CSV values preserved']}
        if args.bench_port: result['wire_bauds']=sorted(set(wire_bauds))
        Path('artifacts/kline-dashboard-check.json').write_text(json.dumps(result,indent=2))
        print(json.dumps(result))
        window.hide();window.deleteLater();app.sendPostedEvents(None,C.QEvent.DeferredDelete)


if __name__=='__main__': main()
