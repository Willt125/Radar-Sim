"""Validation of platform motion and radar-target geometry.

Reference: the closed-form fly-by. A target on a straight line at speed v,
passing the radar at miss distance d, is at along-track position x(t) and has
    range(t)           = sqrt(d^2 + x(t)^2)
    radial velocity(t) = v * x(t) / range(t)
written here from the geometry, independently of the vector code under test.
"""

import math

import matplotlib.pyplot as plt
import numpy as np
import pytest

from radarsim.core import radar_equation as req
from radarsim.core.kinematics import ConstantVelocity, radial_velocity, slant_range
from radarsim.core.units import from_db, to_db

MISS_M = 20e3
SPEED_MPS = 250.0
START_X_M = -50e3  # closest approach at t = 200 s
RADAR = ConstantVelocity(position_m=(0.0, 0.0, 0.0))
TARGET = ConstantVelocity(position_m=(START_X_M, MISS_M, 0.0), velocity_mps=(SPEED_MPS, 0.0, 0.0))


def _x(t):
    return START_X_M + SPEED_MPS * t


def test_position_moves_in_a_straight_line():
    assert TARGET.position(10.0) == pytest.approx((START_X_M + 2500.0, MISS_M, 0.0))
    assert TARGET.position([0.0, 10.0]).shape == (2, 3)
    assert TARGET.velocity(10.0) == pytest.approx((SPEED_MPS, 0.0, 0.0))
    assert TARGET.velocity([0.0, 10.0]).shape == (2, 3)


def test_head_on_closure_with_a_moving_radar():
    # Hand-worked: radar flying east at 200 m/s, target 10 km ahead flying west at
    # 300 m/s. They close at 200 + 300 = 500 m/s, so radial velocity is -500 m/s.
    radar = ConstantVelocity(position_m=(0.0, 0.0, 0.0), velocity_mps=(200.0, 0.0, 0.0))
    target = ConstantVelocity(position_m=(10e3, 0.0, 0.0), velocity_mps=(-300.0, 0.0, 0.0))
    vr = radial_velocity(radar.position(5.0), radar.velocity(5.0),
                         target.position(5.0), target.velocity(5.0))
    assert vr == pytest.approx(-500.0)


def test_radial_velocity_matches_rate_of_change_of_range_in_3d():
    # Independent reference: a central finite difference of slant range, with
    # both platforms moving off-axis, climbing and descending.
    radar = ConstantVelocity(position_m=(1e3, -2e3, 500.0), velocity_mps=(120.0, 40.0, 15.0))
    target = ConstantVelocity(position_m=(30e3, 12e3, 8e3), velocity_mps=(-180.0, 90.0, -25.0))
    t, h = 20.0, 1e-3
    expected = (slant_range(radar.position(t + h), target.position(t + h))
                - slant_range(radar.position(t - h), target.position(t - h))) / (2 * h)
    vr = radial_velocity(radar.position(t), radar.velocity(t),
                         target.position(t), target.velocity(t))
    assert vr == pytest.approx(expected, rel=1e-7)


def test_one_radar_position_broadcasts_against_many_target_positions():
    t = np.array([0.0, 100.0, 200.0])
    r = slant_range(RADAR.position(0.0), TARGET.position(t))  # (3,) against (3, 3)
    assert r == pytest.approx([math.hypot(MISS_M, _x(tt)) for tt in t])


def test_radial_velocity_rejects_coincident_positions():
    with pytest.raises(ValueError, match="coincide"):
        radial_velocity((1.0, 2.0, 3.0), (0.0, 0.0, 0.0), (1.0, 2.0, 3.0), (5.0, 0.0, 0.0))


@pytest.mark.parametrize("t", [0.0, 100.0, 200.0, 300.0, 400.0])
def test_fly_by_range_and_radial_velocity_match_closed_form(t):
    r = slant_range(RADAR.position(t), TARGET.position(t))
    vr = radial_velocity(RADAR.position(t), RADAR.velocity(t),
                         TARGET.position(t), TARGET.velocity(t))
    assert r == pytest.approx(math.hypot(MISS_M, _x(t)))
    assert vr == pytest.approx(SPEED_MPS * _x(t) / math.hypot(MISS_M, _x(t)), abs=1e-9)


def test_radial_velocity_is_zero_at_closest_approach():
    # At t = 200 s the target crosses the line of sight at right angles: no Doppler.
    t = 200.0
    vr = radial_velocity(RADAR.position(t), RADAR.velocity(t),
                         TARGET.position(t), TARGET.velocity(t))
    assert vr == pytest.approx(0.0, abs=1e-9)


def test_fly_by_snr_falls_12_db_where_range_doubles(plot_dir):
    radar = dict(transmit_power=100e3, gain_tx=from_db(35), gain_rx=from_db(35),
                 wavelength=0.03, rcs=1.0, bandwidth=1e6, noise_figure=from_db(4),
                 losses=from_db(6))
    t = np.linspace(0.0, 400.0, 801)
    r = slant_range(RADAR.position(t), TARGET.position(t))
    vr = radial_velocity(RADAR.position(t), RADAR.velocity(t),
                         TARGET.position(t), TARGET.velocity(t))
    snr_db = to_db(req.snr(range_m=r, **radar))

    t_closest = 200.0
    t_double = t_closest + MISS_M * math.sqrt(3) / SPEED_MPS  # range = 2 * miss distance

    def snr_db_at(tt):
        return to_db(req.snr(range_m=slant_range(RADAR.position(tt), TARGET.position(tt)),
                             **radar))

    assert slant_range(RADAR.position(t_double), TARGET.position(t_double)) == pytest.approx(
        2 * MISS_M)
    assert snr_db_at(t_closest) - snr_db_at(t_double) == pytest.approx(12.0412, abs=1e-4)
    assert t[np.argmax(snr_db)] == pytest.approx(t_closest)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
    ax1.plot(t, snr_db)
    ax1.axhline(13.0, ls="--", lw=0.8, color="grey", label="threshold 13 dB")
    ax1.set_ylabel("SNR (dB)")
    ax1.legend(fontsize=8)
    ax1.set_title("Fly-by: 20 km miss distance, 250 m/s, 1 m² target")
    ax2.plot(t, vr)
    ax2.axhline(0.0, lw=0.8, color="grey")
    ax2.set_ylabel("radial velocity (m/s)")
    ax2.set_xlabel("time (s)")
    for ax in (ax1, ax2):
        ax.axvline(t_closest, ls=":", lw=0.8, color="grey")
    fig.tight_layout()
    fig.savefig(plot_dir / "kinematics_fly_by.png", dpi=100)
    plt.close(fig)
