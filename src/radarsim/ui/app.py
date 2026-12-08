"""Stage 0 window: single-pulse SNR versus range for an example radar.

A placeholder for the real views. It shows that the core and the UI are wired
together, and plots the R^-4 fall-off against a detection threshold.
"""

import sys

import numpy as np
import pyqtgraph as pg
from PySide6 import QtWidgets

from radarsim.core import radar_equation as req
from radarsim.core.units import from_db, to_db, wavelength

# A generic X-band search radar. Illustrative values, not any real system.
EXAMPLE_RADAR = {
    "transmit_power": 100e3,  # W peak
    "gain_tx": from_db(35.0),
    "gain_rx": from_db(35.0),
    "wavelength": wavelength(10e9),
    "bandwidth": 1e6,  # Hz
    "noise_figure": from_db(4.0),
    "losses": from_db(6.0),
}
DETECTION_THRESHOLD_DB = 13.0
TARGET_RCS_M2 = (10.0, 1.0, 0.1, 0.01)


def build_window() -> pg.PlotWidget:
    ranges_km = np.linspace(5.0, 300.0, 600)
    plot = pg.PlotWidget(title="Single-pulse SNR versus range (example X-band radar)")
    plot.setLabel("bottom", "Range", units="km")
    plot.setLabel("left", "SNR", units="dB")
    plot.showGrid(x=True, y=True, alpha=0.3)
    plot.addLegend()
    for i, rcs in enumerate(TARGET_RCS_M2):
        snr_db = to_db(req.snr(rcs=rcs, range_m=ranges_km * 1e3, **EXAMPLE_RADAR))
        plot.plot(ranges_km, snr_db, pen=pg.intColor(i, hues=len(TARGET_RCS_M2)),
                  name=f"RCS {rcs:g} m²")
    plot.addItem(pg.InfiniteLine(
        pos=DETECTION_THRESHOLD_DB, angle=0, pen=pg.mkPen("w", style=pg.QtCore.Qt.DashLine),
        label=f"threshold {DETECTION_THRESHOLD_DB:g} dB", labelOpts={"position": 0.9}))
    plot.setYRange(-20, 60)
    plot.resize(900, 560)
    return plot


def main() -> int:
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    window = build_window()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
