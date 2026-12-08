"""Conversions between linear values, decibels and wavelength."""

import numpy as np
from numpy.typing import ArrayLike

from radarsim.core.constants import SPEED_OF_LIGHT


def to_db(power_ratio: ArrayLike) -> np.ndarray:
    """Convert a linear power ratio to decibels."""
    return 10.0 * np.log10(power_ratio)


def from_db(db: ArrayLike) -> np.ndarray:
    """Convert decibels to a linear power ratio."""
    return 10.0 ** (np.asarray(db, dtype=float) / 10.0)


def watts_to_dbm(watts: ArrayLike) -> np.ndarray:
    """Convert power in watts to dBm (decibels relative to 1 mW)."""
    return to_db(watts) + 30.0


def wavelength(frequency_hz: ArrayLike) -> np.ndarray:
    """Free-space wavelength in metres for a frequency in hertz."""
    return SPEED_OF_LIGHT / np.asarray(frequency_hz, dtype=float)
