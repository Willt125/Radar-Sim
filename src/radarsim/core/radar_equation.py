"""The radar range equation, two-way (echo) and one-way (intercept).

All inputs and outputs are SI and linear: watts, metres, square metres,
hertz, and power ratios rather than dB. Functions accept numpy arrays.

References: M. Skolnik, *Introduction to Radar Systems*, ch. 2;
M. Richards, *Fundamentals of Radar Signal Processing*, ch. 2.
"""

import numpy as np
from numpy.typing import ArrayLike

from radarsim.core.constants import BOLTZMANN, T0

FOUR_PI = 4.0 * np.pi


def received_power(
    transmit_power: ArrayLike,
    gain_tx: ArrayLike,
    gain_rx: ArrayLike,
    wavelength: ArrayLike,
    rcs: ArrayLike,
    range_m: ArrayLike,
    losses: ArrayLike = 1.0,
) -> np.ndarray:
    """Echo power at a monostatic radar's receiver, in watts.

    P_r = P_t G_t G_r lambda^2 sigma / ((4 pi)^3 R^4 L)

    The R^4 comes from spreading twice: out to the target and back.
    ``losses`` is a linear factor >= 1 (system losses, not in dB).
    """
    pt, gt, gr, lam, sigma, r, loss = (np.asarray(v, dtype=float) for v in (
        transmit_power, gain_tx, gain_rx, wavelength, rcs, range_m, losses))
    return pt * gt * gr * lam**2 * sigma / (FOUR_PI**3 * r**4 * loss)


def one_way_received_power(
    transmit_power: ArrayLike,
    gain_tx: ArrayLike,
    gain_rx: ArrayLike,
    wavelength: ArrayLike,
    range_m: ArrayLike,
    losses: ArrayLike = 1.0,
) -> np.ndarray:
    """Power a separate receiver (e.g. an RWR) intercepts from a radar, in watts.

    P = P_t G_t G_r lambda^2 / ((4 pi R)^2 L)   (Friis transmission equation)

    Falls with R^2, not R^4: this asymmetry is why a warning receiver
    usually hears a radar long before the radar can see it.
    ``gain_tx`` is the radar antenna's gain toward the receiver, which may be a
    sidelobe rather than the main beam.
    """
    pt, gt, gr, lam, r, loss = (np.asarray(v, dtype=float) for v in (
        transmit_power, gain_tx, gain_rx, wavelength, range_m, losses))
    return pt * gt * gr * lam**2 / ((FOUR_PI * r) ** 2 * loss)


def noise_power(
    bandwidth: ArrayLike,
    noise_figure: ArrayLike = 1.0,
    temperature: float = T0,
) -> np.ndarray:
    """Thermal noise power referred to the receiver input, in watts.

    N = k T0 B F, with F the linear noise figure (1.0 = noiseless receiver).
    """
    b, f = (np.asarray(v, dtype=float) for v in (bandwidth, noise_figure))
    return BOLTZMANN * temperature * b * f


def snr(
    transmit_power: ArrayLike,
    gain_tx: ArrayLike,
    gain_rx: ArrayLike,
    wavelength: ArrayLike,
    rcs: ArrayLike,
    range_m: ArrayLike,
    bandwidth: ArrayLike,
    noise_figure: ArrayLike = 1.0,
    losses: ArrayLike = 1.0,
) -> np.ndarray:
    """Single-pulse signal-to-noise ratio (linear) of a target echo."""
    signal = received_power(
        transmit_power, gain_tx, gain_rx, wavelength, rcs, range_m, losses)
    return signal / noise_power(bandwidth, noise_figure)


def max_detection_range(
    transmit_power: ArrayLike,
    gain_tx: ArrayLike,
    gain_rx: ArrayLike,
    wavelength: ArrayLike,
    rcs: ArrayLike,
    snr_min: ArrayLike,
    bandwidth: ArrayLike,
    noise_figure: ArrayLike = 1.0,
    losses: ArrayLike = 1.0,
) -> np.ndarray:
    """Range in metres at which single-pulse SNR falls to ``snr_min`` (linear).

    R_max = [P_t G_t G_r lambda^2 sigma / ((4 pi)^3 k T0 B F L SNR_min)]^(1/4)

    The fourth root is why RCS reduction buys range slowly: halving RCS
    shortens detection range by only about 16 %.
    """
    pt, gt, gr, lam, sigma, smin, loss = (np.asarray(v, dtype=float) for v in (
        transmit_power, gain_tx, gain_rx, wavelength, rcs, snr_min, losses))
    n = noise_power(bandwidth, noise_figure)
    return (pt * gt * gr * lam**2 * sigma / (FOUR_PI**3 * n * loss * smin)) ** 0.25
