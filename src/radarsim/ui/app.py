"""Stage 0 window: the radar equation, then a target moving past the radar.

A placeholder for the real views. The top plot shows single-pulse SNR against
range for several target sizes; the bottom plot shows SNR and radial velocity
over time as one target flies past.
"""

import sys

import numpy as np
import pyqtgraph as pg
from PySide6 import QtWidgets

from radarsim.core import radar_equation as req
from radarsim.core.kinematics import ConstantVelocity, radial_velocity, slant_range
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

# Fly-by: a 1 m^2 target passing 20 km abeam at 250 m/s.
RADAR_MOTION = ConstantVelocity(position_m=(0.0, 0.0, 0.0))
TARGET_MOTION = ConstantVelocity(position_m=(-50e3, 20e3, 0.0), velocity_mps=(250.0, 0.0, 0.0))
FLY_BY_RCS_M2 = 1.0


def _threshold_line() -> pg.InfiniteLine:
    return pg.InfiniteLine(
        pos=DETECTION_THRESHOLD_DB, angle=0, pen=pg.mkPen("w", style=pg.QtCore.Qt.DashLine),
        label=f"threshold {DETECTION_THRESHOLD_DB:g} dB", labelOpts={"position": 0.9})


def _snr_versus_range(plot: pg.PlotItem) -> None:
    ranges_km = np.linspace(5.0, 300.0, 600)
    plot.setTitle("Single-pulse SNR versus range (example X-band radar)")
    plot.setLabel("bottom", "Range", units="km")
    plot.setLabel("left", "SNR", units="dB")
    plot.showGrid(x=True, y=True, alpha=0.3)
    plot.addLegend()
    for i, rcs in enumerate(TARGET_RCS_M2):
        snr_db = to_db(req.snr(rcs=rcs, range_m=ranges_km * 1e3, **EXAMPLE_RADAR))
        plot.plot(ranges_km, snr_db, pen=pg.intColor(i, hues=len(TARGET_RCS_M2)),
                  name=f"RCS {rcs:g} m²")
    plot.addItem(_threshold_line())
    plot.setYRange(-20, 60)


def _fly_by(snr_plot: pg.PlotItem, vr_plot: pg.PlotItem) -> None:
    t = np.linspace(0.0, 400.0, 801)
    radar_pos, target_pos = RADAR_MOTION.position(t), TARGET_MOTION.position(t)
    r = slant_range(radar_pos, target_pos)
    vr = radial_velocity(radar_pos, RADAR_MOTION.velocity(t),
                         target_pos, TARGET_MOTION.velocity(t))
    snr_db = to_db(req.snr(rcs=FLY_BY_RCS_M2, range_m=r, **EXAMPLE_RADAR))
    t_closest = t[np.argmin(r)]

    snr_plot.setTitle("Fly-by: 1 m² target, 20 km abeam, 250 m/s")
    snr_plot.setLabel("left", "SNR", units="dB")
    snr_plot.showGrid(x=True, y=True, alpha=0.3)
    snr_plot.plot(t, snr_db, pen=pg.mkPen("y", width=2))
    snr_plot.addItem(_threshold_line())

    vr_plot.setLabel("left", "Radial velocity", units="m/s")
    vr_plot.setLabel("bottom", "Time", units="s")
    vr_plot.showGrid(x=True, y=True, alpha=0.3)
    vr_plot.plot(t, vr, pen=pg.mkPen("c", width=2))
    vr_plot.setXLink(snr_plot)
    for plot in (snr_plot, vr_plot):
        plot.addItem(pg.InfiniteLine(
            pos=t_closest, angle=90, pen=pg.mkPen("w", style=pg.QtCore.Qt.DotLine)))
    note = pg.TextItem(
        "closest approach: radial velocity 0.\n"
        "A pulse-Doppler radar's clutter notch\nwould hide the target here (not modelled yet).",
        anchor=(0, 1))
    note.setPos(t_closest + 0.0125 * (t[-1] - t[0]), 0.75 * vr.min())
    vr_plot.addItem(note, ignoreBounds=True)


def build_window() -> pg.GraphicsLayoutWidget:
    window = pg.GraphicsLayoutWidget(title="Radar-Sim, stage 0")
    _snr_versus_range(window.addPlot(row=0, col=0))
    _fly_by(window.addPlot(row=1, col=0), window.addPlot(row=2, col=0))
    window.resize(900, 900)
    return window


def main() -> int:
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    window = build_window()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
