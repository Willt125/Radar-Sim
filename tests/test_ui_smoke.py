"""The stage 0 window builds and draws without errors (offscreen)."""

import pytest

pytest.importorskip("PySide6")
pytest.importorskip("pyqtgraph")


def test_window_builds(plot_dir):
    from PySide6 import QtWidgets

    from radarsim.ui.app import build_window

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = build_window()
    window.show()
    app.processEvents()
    assert window.grab().save(str(plot_dir / "ui_stage0_window.png"))
    window.close()
