"""Platform motion and the geometry between two platforms.

Coordinates are a flat, local east-north-up frame in metres, with the radar
usually at the origin. Earth curvature arrives with propagation (stage 2).
Every function takes arrays, so a whole time series is one call.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike


@dataclass(frozen=True)
class ConstantVelocity:
    """Straight-line motion at constant velocity.

    ``position_m`` is the position at t = 0 and ``velocity_mps`` the velocity,
    both 3-vectors (east, north, up).
    """

    position_m: tuple[float, float, float]
    velocity_mps: tuple[float, float, float] = (0.0, 0.0, 0.0)

    def position(self, t_s: ArrayLike) -> np.ndarray:
        """Position at time(s) ``t_s``: shape (3,) for a scalar, (n, 3) for n times."""
        t = np.asarray(t_s, dtype=float)
        return np.asarray(self.position_m) + np.multiply.outer(t, self.velocity_mps)

    def velocity(self, t_s: ArrayLike) -> np.ndarray:
        """Velocity at time(s) ``t_s``, shaped like :meth:`position`."""
        t = np.asarray(t_s, dtype=float)
        return np.broadcast_to(self.velocity_mps, t.shape + (3,)).astype(float)


def slant_range(from_m: ArrayLike, to_m: ArrayLike) -> np.ndarray:
    """Straight-line distance in metres between positions (last axis = 3)."""
    return np.linalg.norm(np.asarray(to_m, float) - np.asarray(from_m, float), axis=-1)


def radial_velocity(
    from_m: ArrayLike, from_vel_mps: ArrayLike, to_m: ArrayLike, to_vel_mps: ArrayLike,
) -> np.ndarray:
    """Rate of change of range, in m/s: positive when opening, negative when closing.

    This is the velocity a Doppler radar measures. It is zero when the target
    moves perpendicular to the line of sight, which is the geometry behind
    "beaming" a pulse-Doppler radar into its clutter notch.

    Raises ``ValueError`` if the two positions coincide anywhere, where the
    line of sight and so the radial velocity are undefined.
    """
    los = np.asarray(to_m, float) - np.asarray(from_m, float)
    rel_vel = np.asarray(to_vel_mps, float) - np.asarray(from_vel_mps, float)
    distance = np.linalg.norm(los, axis=-1)
    if np.any(distance == 0.0):
        raise ValueError("radial velocity is undefined where the two positions coincide")
    return np.sum(rel_vel * los, axis=-1) / distance
