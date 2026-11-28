"""Exercise grouped-map controls and rendering without hardware or user files."""
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W, QtTest as T
from gktuner.app import MainWindow
from gktuner.core import BinaryDocument, Definition
from tests.workspace_fixture import create_demo


def main():
    app=W.QApplication(['group-ui-check'])
    if not G.QFontDatabase().families(): G.QFontDatabase.addApplicationFont('C:/Windows/Fonts/segoeui.ttf')
    app.setStyle('Fusion')
    errors=[]
    cases=[]
    output=Path(__file__).resolve().parents[1]/'artifacts'
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        binary,xdf=create_demo(folder)
        window=MainWindow(C.QSettings(str(folder/'test.ini'),C.QSettings.IniFormat))
        window.error=lambda value: errors.append(str(value))
        window.auto_tile.setChecked(False)
        window.document=BinaryDocument(binary)
        window.definition=Definition(xdf)
        window.populate_tree()
        window.resize(1440,900)
        window.show()
        group=window.group_maps(window.definition.maps[:2])
        original=bytes(window.document.data)
        for width,height,scale in ((1366,768,100),(1536,864,125),(1920,1080,125)):
            for theme in ('Light','Dark'):
                window.resize(width,height)
                window.ui_scale.setValue(scale)
                window.theme_choice.setCurrentText(theme)
                window.apply_appearance(False)
                window.fit_editor(group)
                T.QTest.qWait(80)
                for mode in ('Side by side','Stacked','Active table'):
                    group.arrangement.setCurrentText(mode)
                    T.QTest.qWait(30)
                    group.overlay.grab()
                    assert len(group.overlay.layers)==2
                    assert group.overlay.points
                    assert group.subwindow.width()<=window.mdi.viewport().width()+2, (width,height,scale,theme,mode,group.subwindow.size(),window.mdi.viewport().size(),group.minimumSizeHint())
                    assert group.subwindow.height()<=window.mdi.viewport().height()+2, (width,height,scale,theme,mode,group.subwindow.size(),window.mdi.viewport().size(),group.minimumSizeHint())
                    assert group.list.isVisibleTo(group)
                    assert sum(frame.isVisibleTo(group) for frame in group.frames.values()) == (1 if mode == 'Active table' else 2)
                    cases.append([width,height,scale,theme,mode])
                group.arrangement.setCurrentText('Side by side')
                T.QTest.qWait(50)
                window.grab().save(str(output/f'map-group-{width}x{height}-{scale}-{theme.lower()}.png'))

        # Drive a real context-menu event over an existing rectangular selection.
        window.resize(1440,900)
        window.ui_scale.setValue(100)
        window.apply_appearance(False)
        window.fit_editor(group)
        first=group.members[0]
        group.activate(first)
        first.table.setRangeSelected(W.QTableWidgetSelectionRange(0,0,2,2),True)
        first.table.setFocus()
        T.QTest.qWait(50)
        selected=first.selected_cells()
        before=bytes(first.buffer.data)
        picked=[]
        def choose_smooth():
            menu=app.activePopupWidget()
            assert isinstance(menu,W.QMenu)
            action=next(action for action in menu.actions() if action.text()=='Smooth selected cells')
            assert action.isEnabled()
            picked.append(action.text())
            action.trigger()
            menu.close()
        C.QTimer.singleShot(30,choose_smooth)
        point=first.table.visualItemRect(first.table.item(1,1)).center()
        event=G.QContextMenuEvent(G.QContextMenuEvent.Mouse,point,first.table.viewport().mapToGlobal(point))
        app.sendEvent(first.table.viewport(),event)
        assert picked==['Smooth selected cells']
        assert first.selected_cells()==selected
        assert bytes(first.buffer.data)!=before
        assert bytes(window.document.data)==original
        first.buffer.undo()
        window.refresh_map()
        # Focus changes bind keyboard/global commands to the clicked table.
        second=group.members[1]
        T.QTest.mouseClick(second.table.viewport(),C.Qt.LeftButton,pos=second.table.visualItemRect(second.table.item(0,0)).center())
        assert window.active_editor is second and group.active_editor is second
        group.graph_action.trigger()
        assert not group.overlay.isVisibleTo(group)
        group.graph_action.trigger()
        assert group.overlay.isVisibleTo(group)
        group.list.setCurrentItem(group.rows[first])
        assert window.active_editor is first
        assert not errors,errors
        assert window.clear_editors()
        window.deleteLater()
        app.sendPostedEvents(None,C.QEvent.DeferredDelete)
    report={'passed':True,'layout_cases':cases,'checks':['real context-menu smoothing preserves selection','per-map draft isolation','table click changes active map','embedded graph toggle','map-list activation'],'hardware_connections':0}
    (output/'map-group-ui-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__': main()
