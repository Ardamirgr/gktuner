"""Review screenshots with synthetic data and disposable settings."""
import os
import tempfile
from pathlib import Path
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W, QtTest as T
from gktuner.app import MainWindow
from gktuner.core import BinaryDocument, Definition
from tests.workspace_fixture import create_demo
from gktuner.properties import ItemProperties
from gktuner.adx_tools import AdxHeaderDialog


def main():
    app = W.QApplication(['review-preview'])
    for font in ('segoeui.ttf', 'segoeuib.ttf', 'trebuc.ttf'):
        G.QFontDatabase.addApplicationFont('C:/Windows/Fonts/' + font)
    output = Path(__file__).resolve().parents[1] / 'artifacts'
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        window = MainWindow(C.QSettings(str(folder / 'preview.ini'), C.QSettings.IniFormat))
        binary, xdf = create_demo(folder)
        window.document, window.definition = BinaryDocument(binary), Definition(xdf)
        window.populate_tree()
        window.resize(1600, 1000)
        window.show()
        first = window.open_map(window.definition.maps[0])
        second = window.open_map(window.definition.maps[1])
        window.compare = window.document.original
        window.compare_name = 'Synthetic reference'
        second.set_compare_mode('Difference')
        second.compare_action.trigger()
        window.tile_editors(True)
        for theme in ('Light', 'Dark'):
            window.theme_choice.setCurrentText(theme)
            window.apply_appearance(False)
            T.QTest.qWait(50)
            window.grab().save(str(output / f'gk-tuner-review-{theme.lower()}.png'))
        first.item.decimals = 4
        first.refresh()
        window.mdi.setActiveSubWindow(first.subwindow)
        first.table.editItem(first.table.item(0,0))
        app.processEvents()
        first.subwindow.grab().save(str(output / 'gk-tuner-review-cell.png'))
        field = first.table.findChild(W.QLineEdit)
        T.QTest.keyClick(field, C.Qt.Key_Escape)
        props = ItemProperties(window, first.item)
        props.show()
        app.processEvents()
        props.grab().save(str(output / 'gk-tuner-review-properties.png'))
        props.reject()
        header = AdxHeaderDialog(window, new=True)
        header.show()
        app.processEvents()
        header.grab().save(str(output / 'gk-tuner-review-adx-header.png'))
        header.reject()
        window.deleteLater()
        app.sendPostedEvents(None, C.QEvent.DeferredDelete)
    print('Rendered Light/Dark maps, four-decimal cell, Properties and ADX header. No hardware accessed.')


if __name__ == '__main__':
    main()

