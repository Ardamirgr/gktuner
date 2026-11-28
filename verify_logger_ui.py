from tests.workspace_fixture import open_workspace
"""Exercise the real embedded CCP dashboard on Windows without any adapter I/O."""
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "windows"
from gktuner.app import MainWindow
from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W, QtTest as T


def main():
    app = W.QApplication(["gktuner-logger-check"])
    app.setStyle("Fusion")
    output = Path(__file__).resolve().parents[1] / "artifacts"
    with tempfile.TemporaryDirectory() as folder, patch("gktuner.can_support.available_adapters", return_value=[]):
        settings = C.QSettings(str(Path(folder) / "settings.ini"), C.QSettings.IniFormat)
        settings.setValue('ui_scale', 150)
        window = MainWindow(settings)
        window.setAttribute(C.Qt.WA_DontShowOnScreen)
        window.resize(1600, 1000)
        errors = []
        window.error = lambda value: errors.append(str(value))
        window.show()
        window.stack.setCurrentIndex(1)
        dashboard = window.ccp_dashboard
        page = dashboard.page
        console = []
        page.javaScriptConsoleMessage = lambda level, message, line, source: console.append(f"{line}: {message}")

        def js(expression):
            results = []
            loop = C.QEventLoop()
            page.runJavaScript(expression, lambda value: (results.append(value), loop.quit()))
            C.QTimer.singleShot(3000, loop.quit)
            loop.exec_()
            if not results:
                raise AssertionError("JavaScript callback timed out")
            return results[0]

        def wait_for(expression):
            deadline = C.QDeadlineTimer(12000)
            while not deadline.hasExpired():
                if js(expression):
                    return
                loop = C.QEventLoop()
                C.QTimer.singleShot(100, loop.quit)
                loop.exec_()
            raise AssertionError(f"Dashboard timed out: {expression}\n{console}\n{errors}")

        def mouse_point(selector, fraction=None):
            js(f"document.querySelector({json.dumps(selector)}).scrollIntoView({{block:'center'}})")
            T.QTest.qWait(50)
            point = js("(()=>{const r=document.querySelector(" + json.dumps(selector) + ").getBoundingClientRect();return {x:r.left+" +
                       (f"52+(r.width-67)*{fraction}" if fraction is not None else "r.width/2") +
                       ",y:r.top+r.height/2,width:innerWidth,height:innerHeight}})()")
            return C.QPoint(round(point['x'] * dashboard.view.width() / point['width']),
                            round(point['y'] * dashboard.view.height() / point['height']))

        def click(selector):
            point = mouse_point(selector)
            T.QTest.mouseClick(dashboard.view.focusProxy(), C.Qt.LeftButton, pos=point)
            T.QTest.qWait(50)

        def assert_visible(selector):
            geometry = js("(()=>{const e=document.querySelector(" + json.dumps(selector) + ");const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,width:r.width,height:r.height,viewportWidth:innerWidth,viewportHeight:innerHeight}})()")
            visible = geometry['width'] > 0 and geometry['top'] >= 0 and geometry['bottom'] <= geometry['viewportHeight'] and geometry['left'] >= 0 and geometry['right'] <= geometry['viewportWidth']
            if not visible:
                window.grab().save(str(output / 'gk-tuner-logger-interaction-failure.png'))
            assert visible, (selector, geometry, window.ui_scale.value(), window.size().width(), window.size().height())

        wait_for("typeof state!=='undefined' && nativeReady && state.source==='empty' && state.rows.length===0 && document.querySelectorAll('canvas').length===6")
        assert js("document.getElementById('sample-button')===null && typeof loadSample==='undefined'")
        assert not hasattr(window, 'open_demo')
        # Test-only CSV fixture. No sample data or generator ships in the app.
        columns = list(dict.fromkeys(['t_s','cycle'] + [s['column'] for s in js('state.meta.signals')]))
        fixture_path = Path(folder) / 'drive-fixture.csv'
        lines = [','.join(columns)]
        for i in range(2989):
            lines.append(','.join(str(i*.01 if c=='t_s' else 800+i if c=='RPM' else 30+i%70 if c=='LOAD_FINAL' else i%100) for c in columns))
        fixture_path.write_text('\n'.join(lines)+'\n')
        def load_fixture_log():
            dashboard.open_log(fixture_path)
            wait_for("state.source==='imported' && state.name==='drive-fixture.csv' && state.rows.length===2989")
        load_fixture_log()
        # A selected log point survives detaching/docking and highlights a map
        # without changing its edit selection or calibration bytes.
        import xml.etree.ElementTree as E
        open_workspace(window)
        editor = window.active_editor
        for which, units in (('x', 'RPM'), ('y', 'mg/stroke')):
            E.SubElement(editor.item.node.find(f"XDFAXIS[@id='{which}']"), 'units').text = units
        calibration = bytes(window.document.data)
        window.stack.setCurrentIndex(1)
        js("setData(['t_s','RPM','LOAD_FINAL'],[{t_s:0,RPM:1200,LOAD_FINAL:30},{t_s:1,RPM:1400,LOAD_FINAL:35},{t_s:2,RPM:1600,LOAD_FINAL:40}],'Tracing fixture','imported')")
        js("$('log-position').value='1';$('log-position').dispatchEvent(new Event('input'))")
        wait_for("state.cursor===1 && state.pinnedCursor===1")
        T.QTest.qWait(100)
        assert window.log_playhead.time == 1
        assert editor.log_link.cells == {(1,1),(1,2),(2,1),(2,2)}, (editor.log_link.cells, window.log_playhead.channels)
        page_before = dashboard.page
        window.log_popout.click()
        T.QTest.qWait(100)
        assert window.log_viewer_window.isVisible() and window.stack.currentIndex() == 0
        assert dashboard.page is page_before and js("state.name") == 'Tracing fixture'
        js("$('log-position').value='2';$('log-position').dispatchEvent(new Event('input'))")
        T.QTest.qWait(100)
        assert window.log_playhead.time == 2 and editor.log_link.cells == {(2,2)}
        point = mouse_point('canvas', .5)
        T.QTest.mouseClick(dashboard.view.focusProxy(), C.Qt.LeftButton, pos=point)
        wait_for('state.pinnedCursor===1')
        js("document.querySelector('.chart-wrap').dispatchEvent(new Event('mouseleave'))")
        T.QTest.qWait(100)
        assert window.log_playhead.time == 1 and len(editor.log_link.cells) == 4
        js("state.source='live';state.followLive=false;updateLiveUI();$('follow-live').click()")
        T.QTest.qWait(100)
        assert window.log_playhead.time == 2 and js('state.pinnedCursor==null')
        csv_path = Path(folder) / 'trace.csv'
        csv_path.write_text('t_s,RPM,LOAD_FINAL\n0,1200,30\n1,1400,35\n')
        dashboard.open_log(csv_path)
        wait_for("state.name==='trace.csv' && state.rows.length===2")
        js("$('log-position').value='1';$('log-position').dispatchEvent(new Event('input'))")
        T.QTest.qWait(100)
        assert window.log_playhead.time == 1 and len(editor.log_link.cells) == 4
        assert bytes(window.document.data) == calibration and not editor.pending
        window.grab().save(str(output / 'gk-tuner-log-map-highlight.png'))
        window.log_viewer_window.grab().save(str(output / 'gk-tuner-detached-log-viewer.png'))
        window.log_viewer_window.close()
        window.stack.setCurrentIndex(1)
        assert dashboard.page is page_before
        load_fixture_log()
        T.QTest.qWait(100)
        assert not editor.log_link.cells
        assert js("Array.from($('can_interface').options).map(o=>o.value).join(',')") == 'gs_usb,pcan,slcan,vector'
        js("$('can_interface').value='pcan';$('can_interface').dispatchEvent(new Event('change'))")
        assert js("$('channel').value") == 'PCAN_USBBUS1'
        js("$('can_interface').value='slcan';$('can_interface').dispatchEvent(new Event('change'))")
        assert js("getComputedStyle($('serial_baud').parentElement).display") != 'none'
        js("$('can_interface').value='gs_usb';$('can_interface').dispatchEvent(new Event('change'))")
        assert js("$('channel').value") == '0'
        assert abs(dashboard.view.zoomFactor() - 1.5) < .001, ('saved startup scale', dashboard.view.zoomFactor())
        reload_loop = C.QEventLoop()
        page.loadFinished.connect(reload_loop.quit)
        page.triggerAction(page.Reload)
        C.QTimer.singleShot(5000, reload_loop.quit)
        reload_loop.exec_()
        page.loadFinished.disconnect(reload_loop.quit)
        wait_for("typeof state!=='undefined' && state.rows.length===2989 && document.querySelectorAll('canvas').length===6")
        assert abs(dashboard.view.zoomFactor() - 1.5) < .001, ('reloaded scale', dashboard.view.zoomFactor())
        assert js("$('settings').classList.contains('open') && $('settings-toggle').getAttribute('aria-expanded')==='true'")
        # Round trips retain the same dashboard and must never produce a native
        # top-level combo box or discard its open connection controls.
        initial_top_levels = {w for w in W.QApplication.topLevelWidgets() if w.isVisible()}
        for _ in range(3):
            window.log_mode.setCurrentIndex(1)
            T.QTest.qWait(50)
            window.log_mode.setCurrentIndex(0)
            T.QTest.qWait(50)
            assert dashboard.view is not None and dashboard.view.zoomFactor() == 1.5
            assert window.rate.isHidden() and not window.rate.isWindow()
            assert {w for w in W.QApplication.topLevelWidgets() if w.isVisible()} == initial_top_levels
            assert js("$('settings').classList.contains('open')")
        assert js("state.rows.length") == 2989
        assert js("document.querySelectorAll('.signal-item').length") == 103
        assert window.session.snapshot()["state"] == "idle"
        assert not errors, errors
        assert not js("document.getElementById('notice').textContent"), console
        # Actual Qt mouse events verify browser hit testing, rather than calling
        # DOM click handlers directly. Check small windows and every scale edge.
        interaction_cases = []
        for width, height in ((1920, 1080), (1536, 864), (1050, 680)):
            for scale in (100, 125, 150, 200):
                window.resize(width, height)
                window.ui_scale.setValue(scale)
                window.apply_appearance(False)
                T.QTest.qWait(150)
                assert abs(dashboard.view.zoomFactor() - scale / 100) < .001
                js("window.scrollTo(0,0);document.querySelector('.sidebar').scrollTop=0")
                for selector in ('#mode-record', '#mode-monitor', '#capture-button', '#settings-toggle'):
                    assert_visible(selector)
                if js("$('settings').classList.contains('open')"):
                    click('#settings-toggle')
                click('#settings-toggle')
                assert js("$('settings').classList.contains('open')")
                for selector in ('#channel', '#bitrate', '#rate'):
                    mouse_point(selector)
                    assert_visible(selector)
                click('#settings-toggle')
                click('.chart-actions button')
                wait_for("!$('plot-modal').hidden")
                assert_visible('.modal')
                assert_visible('#modal-close')
                assert_visible('#modal-save')
                click('#modal-close')
                wait_for("$('plot-modal').hidden")
                for fraction in (.2, .7, .95):
                    point = mouse_point('canvas', fraction)
                    event = G.QMouseEvent(C.QEvent.MouseMove, C.QPointF(point), C.Qt.NoButton, C.Qt.NoButton, C.Qt.NoModifier)
                    W.QApplication.sendEvent(dashboard.view.focusProxy(), event)
                    T.QTest.qWait(80)
                    # Error in displayed X location, expressed in native pixels.
                    error = js("(()=>{const r=document.querySelector('canvas').getBoundingClientRect();const v=view();return Math.abs((state.cursor-v[0])/(v[1]-v[0])-" + str(fraction) + ")*(r.width-67)*devicePixelRatio})()")
                    assert error < 3, (width, height, scale, fraction, error)
                clear_of_cursor = js("(()=>{const card=document.querySelector('.chart-card'),tip=card.querySelector('.value-tooltip'),r=tip.getBoundingClientRect();return !tip.hidden && (r.left>=card._pointerX+12 || r.right<=card._pointerX-12)})()")
                assert clear_of_cursor, (width, height, scale, 'tooltip covers cursor')
                interaction_cases.append([width, height, scale])
        # 1080p at Windows 125% exposes about 1536 x 864 logical pixels.
        for width,height,scale in ((1536,800,100),(1920,1080,125),(1536,864,125)):
            window.resize(width,height)
            window.ui_scale.setValue(scale)
            window.apply_appearance(False)
            T.QTest.qWait(150)
            js("window.scrollTo(0,0);document.querySelector('.sidebar').scrollTop=0;document.querySelector('.capture-controls').scrollTop=0;if(!$('settings').classList.contains('open'))$('settings-toggle').click()")
            for transport in (0,1):
                window.log_mode.setCurrentIndex(transport)
                wait_for("state.meta.transport==='" + ('kline' if transport else 'can') + "' && !state.switching")
                if transport==0:
                    js("$('can_interface').value='slcan';$('can_interface').dispatchEvent(new Event('change'))")
                geometry=js("(()=>{const r=$('signal-list').getBoundingClientRect();return {top:r.top,bottom:r.bottom,height:r.height,viewport:innerHeight}})()")
                assert geometry['height']>=90 and geometry['top']+90<=geometry['viewport'], (width,height,scale,transport,geometry)
            window.log_mode.setCurrentIndex(0)
            wait_for("state.meta.transport==='can' && !state.switching")
            window.grab().save(str(output / f'logger-layout-{width}x{height}-{scale}.png'))
        js("$('can_interface').value='gs_usb';$('can_interface').dispatchEvent(new Event('change'))")
        assert js("document.querySelectorAll('input[type=range]').length===1 && $('channel').tagName==='SELECT' && !$('can-ports')")
        window.resize(1600, 1000)
        window.ui_scale.setValue(100)
        window.apply_appearance(False)
        T.QTest.qWait(150)
        js("window.scrollTo(0,0);document.querySelector('.sidebar').scrollTop=0")
        session = window.session
        def fake_start(names, channel, bitrate, rate, mode):
            session.state, session.mode, session.fields = 'recording', mode, ['t_s', 'RPM']
        def fake_stop():
            session.state = 'stopped'
        with patch.object(session, 'start', side_effect=fake_start) as start, patch.object(session, 'stop', side_effect=fake_stop):
            for mode in ('monitor', 'record'):
                click('#mode-' + mode)
                assert js('state.sessionMode') == mode
                click('#capture-button')
                wait_for("state.status==='recording'")
                assert start.call_args.args[-1] == mode
                click('#capture-button')
                wait_for("state.status==='stopped'")
        load_fixture_log()
        js("$('signal-search').value='RPM';renderSignalList()")
        assert js("document.querySelectorAll('.signal-item').length") < 103
        js("$('signal-search').value='';renderSignalList()")
        click('#zoom-in')
        assert js("state.view!==null")
        assert_visible('#log-position')
        assert js("getComputedStyle($('log-position')).webkitAppearance") == 'none'
        click('#log-position')
        T.QTest.keyClick(dashboard.view.focusProxy(), C.Qt.Key_Home)
        wait_for("view()[0]<.01")
        T.QTest.keyClick(dashboard.view.focusProxy(), C.Qt.Key_End)
        wait_for("state.pinnedCursor===tAt(state.rows.length-1) && view()[0]>1")
        T.QTest.qWait(150)
        window.grab().save(str(output / 'gk-tuner-logger-blue-scrollbar.png'))
        js("$('fit-view').click();$('add-graph').click()")
        assert js("!$('plot-modal').hidden && state.graphs.length===7")
        js("$('modal-save').click()")
        assert js("$('plot-modal').hidden")
        if not js("$('settings').classList.contains('open')"):
            click('#settings-toggle')
        assert js("$('settings').classList.contains('open')")
        T.QTest.qWait(200)
        window.grab().save(str(output / "gk-tuner-logging-light.png"))
        window.theme_choice.setCurrentText("Dark")
        window.apply_appearance(False)
        wait_for("document.documentElement.dataset.theme==='dark'")
        wait_for("getComputedStyle(document.querySelector('.charts')).backgroundColor==='rgb(45, 49, 56)'")
        T.QTest.qWait(200)
        window.grab().save(str(output / "gk-tuner-logging-dark.png"))
        window.palette_editor.set_colour('surface', '#243b48')
        window.palette_editor.set_colour('accent', '#9d79c5')
        window.palette_editor.set_colour('text', '#f2eaff')
        wait_for("getComputedStyle(document.querySelector('.charts')).backgroundColor==='rgb(36, 59, 72)'")
        wait_for("customPalette.accent==='#9d79c5' && customPalette.text==='#f2eaff'")
        T.QTest.qWait(150)
        window.grab().save(str(output / 'gk-tuner-logger-custom-palette.png'))
        window.palette_editor.reset()
        wait_for("getComputedStyle(document.querySelector('.charts')).backgroundColor==='rgb(45, 49, 56)'")
        wait_for("Object.keys(customPalette).length===0")
        click('.chart-actions button')
        wait_for("!$('plot-modal').hidden")
        T.QTest.qWait(150)
        window.grab().save(str(output / 'gk-tuner-logger-trace-settings.png'))
        click('#modal-close')
        # Use the actual CSV parser/import path and native export dialog, offline.
        opened = Path(folder) / 'opened.csv'
        opened.write_text('t_s,RPM,TCO\n0,800,50\n1,900,51\n')
        with patch.object(W.QFileDialog, 'getOpenFileName', return_value=(str(opened), 'CSV')):
            js("$('import-button').click()")
            wait_for("state.name==='opened.csv' && state.rows.length===2")
        T.QTest.qWait(100)
        assert settings.value('last_log_path') == str(opened.resolve())
        bad = Path(folder) / 'invalid.csv'; bad.write_text('no rows')
        with patch.object(W.QFileDialog, 'getOpenFileName', return_value=(str(bad), 'CSV')):
            js("$('import-button').click()")
            wait_for("!$('notice').hidden")
        assert settings.value('last_log_path') == str(opened.resolve())
        js("showNotice('')")
        assert js("state.rows.length") == 2
        export_path = str(Path(folder) / "export.csv")
        with patch.object(W.QFileDialog, "getSaveFileName", return_value=(export_path, "CSV (*.csv)")):
            js("$('download-button').click()")
            wait_for("true")
            deadline = C.QDeadlineTimer(5000)
            while not Path(export_path).is_file() and not deadline.hasExpired():
                app.processEvents()
            assert Path(export_path).is_file(), "CSV download did not finish"
        assert "RPM" in Path(export_path).read_text()
        def reload_dashboard():
            page.triggerAction(page.Reload)
            T.QTest.qWait(300)
            wait_for("typeof nativeReady!=='undefined' && nativeReady")
        reload_dashboard()
        wait_for("state.name==='opened.csv' && state.rows.length===2")
        opened.unlink()
        reload_dashboard()
        wait_for("state.source==='empty' && state.rows.length===0 && $('notice').textContent.includes('Last log unavailable')")
        assert settings.value('last_log_path') == str(opened.resolve())
        assert not console, console
        window.hide()
        window.deleteLater()
        app.sendPostedEvents(None, C.QEvent.DeferredDelete)
        print(json.dumps({"fixture_rows": 2989, "signals": 103,
                          "checks": ["metadata", "empty startup", "last log restoration", "missing log", "native CSV import", "invalid CSV preserves last log", "six traces", "filter", "zoom", "fit",
                                     "trace settings", "themes", "CSV import", "CSV export",
                                     "real gear clicks", "connection controls", "monitor/CSV start/stop", "cursor alignment",
                                     "detached log viewer retains data", "pinned log position", "read-only map operating-region tracing",
                                     "blue time slider mouse/keyboard", "saved startup scaling", "scaling after reload",
                                     "K-line/CCP round trips", "connection settings visible by default", "custom palette and reset"],
                          "window_and_scale_cases": interaction_cases,
                          "hardware_connections": 0}))


if __name__ == "__main__":
    main()
