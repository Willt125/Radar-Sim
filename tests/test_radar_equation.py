"""Validation of the radar equation against independent reference values.

Reference values are computed by hand or are standard published figures,
never by calling the code under test.
"""

import matplotlib.pyplot as plt
import numpy as np
import pytest

from radarsim.core import radar_equation as req
from radarsim.core.units import from_db, to_db, watts_to_dbm, wavelength

# 1 MW, 40 dB antenna, 10 GHz (lambda = 0.03 m), 1 m^2 target at 100 km:
# 1e6 * 1e4 * 1e4 * 0.03^2 * 1 / ((4 pi)^3 * 1e20), worked by hand.
HAND_EXAMPLE = dict(transmit_power=1e6, gain_tx=1e4, gain_rx=1e4,
                    wavelength=0.03, rcs=1.0, range_m=100e3)
HAND_EXAMPLE_WATTS = 4.5353720e-13


def test_received_power_matches_hand_calculation():
    assert req.received_power(**HAND_EXAMPLE) == pytest.approx(HAND_EXAMPLE_WATTS, rel=1e-7)


def test_thermal_noise_floor_is_minus_174_dbm_per_hz():
    # The standard figure: kT0 at 290 K is -174 dBm in 1 Hz (-173.975 exactly).
    assert watts_to_dbm(req.noise_power(bandwidth=1.0)) == pytest.approx(-173.975, abs=1e-3)


def test_wavelength_at_10_ghz():
    assert wavelength(10e9) == pytest.approx(0.0299792458)


def test_doubling_range_costs_12_db_two_way_and_6_db_one_way():
    r = np.array([50e3, 100e3])
    two_way = to_db(req.received_power(1e6, 1e4, 1e4, 0.03, 1.0, r))
    one_way = to_db(req.one_way_received_power(1e6, 1e4, 1.0, 0.03, r))
    assert two_way[0] - two_way[1] == pytest.approx(12.0412, abs=1e-4)
    assert one_way[0] - one_way[1] == pytest.approx(6.0206, abs=1e-4)


def test_halving_rcs_cuts_detection_range_by_16_percent():
    common = dict(transmit_power=1e6, gain_tx=1e4, gain_rx=1e4, wavelength=0.03,
                  snr_min=from_db(13.0), bandwidth=1e6, noise_figure=from_db(4.0))
    r1 = req.max_detection_range(rcs=1.0, **common)
    r_half = req.max_detection_range(rcs=0.5, **common)
    assert r_half / r1 == pytest.approx(0.5 ** 0.25)  # 0.8409


def test_snr_at_max_detection_range_equals_threshold():
    radar = dict(transmit_power=100e3, gain_tx=from_db(35), gain_rx=from_db(35),
                 wavelength=0.03, rcs=2.0, bandwidth=1e6, noise_figure=from_db(4),
                 losses=from_db(6))
    snr_min = from_db(13.0)
    r_max = req.max_detection_range(snr_min=snr_min, **radar)
    assert req.snr(range_m=r_max, **radar) == pytest.approx(snr_min)


def test_intercept_receiver_outranges_radar(plot_dir):
    """A 0 dBi warning receiver at -60 dBm sensitivity hears the radar far
    beyond the radar's own detection range of a 1 m^2 target."""
    radar = dict(transmit_power=100e3, gain_tx=from_db(35), wavelength=0.03)
    r = np.linspace(10e3, 1000e3, 500)
    echo_snr_db = to_db(req.snr(gain_rx=from_db(35), rcs=1.0, range_m=r,
                                bandwidth=1e6, noise_figure=from_db(4),
                                losses=from_db(6), **radar))
    intercept_dbm = watts_to_dbm(req.one_way_received_power(gain_rx=1.0, range_m=r, **radar))

    radar_detects = r[echo_snr_db >= 13.0].max()
    rwr_detects = r[intercept_dbm >= -60.0].max()
    assert rwr_detects > 3 * radar_detects

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(r / 1e3, echo_snr_db, label="radar echo SNR (dB), 1 m² target")
    ax.plot(r / 1e3, intercept_dbm + 60.0, label="RWR margin over -60 dBm (dB)")
    ax.axhline(13.0, ls="--", lw=0.8, color="grey", label="radar threshold 13 dB")
    ax.axhline(0.0, ls=":", lw=0.8, color="grey", label="RWR threshold")
    ax.set_xlabel("range (km)")
    ax.set_ylabel("dB")
    ax.legend(fontsize=8)
    ax.set_title("Two-way echo versus one-way intercept")
    fig.tight_layout()
    fig.savefig(plot_dir / "radar_equation_intercept.png", dpi=100)
    plt.close(fig)
