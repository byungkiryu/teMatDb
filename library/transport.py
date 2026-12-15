"""Temperature-dependent curves for the teMatDb viewer.

Read the converted v1.1.6 CSV without rounding the values. Each property
has its own temperature grid. The common transport interval excludes the
separately digitized ZT curve, whose overlap is computed by the plots.
"""

from dataclasses import dataclass

import numpy as np


class Curve:
    """Digitized points in source order and a linear interpolant in kelvin."""

    def __init__(self, points):
        self._points = np.asarray(points, dtype=float)
        # A few digitized traces run backwards or repeat an abscissa.
        # Preserve their original order at ties, including both observations.
        order = np.argsort(self._points[:, 0], kind="stable")
        self._T, self._value = self._points[order].T

    def raw_data(self):
        return self._points.copy()

    def raw_interval(self):
        return self._T[0], self._T[-1]

    def __call__(self, temperature):
        # np.interp holds both endpoint values outside the measured range.
        return np.interp(temperature, self._T, self._value)


@dataclass(frozen=True)
class Material:
    Seebeck: Curve
    elec_resi: Curve
    thrm_cond: Curve
    ZT: Curve

    @property
    def min_raw_T(self):
        return max(c.raw_interval()[0] for c in (self.Seebeck, self.elec_resi, self.thrm_cond))

    @property
    def max_raw_T(self):
        return min(c.raw_interval()[1] for c in (self.Seebeck, self.elec_resi, self.thrm_cond))


def load_material(df, sample_id):
    """Return the four curves in SI units, or None for an incomplete sample."""
    sample = df.loc[df["sample_id"] == sample_id]
    curves = []
    for name in ("alpha", "rho", "kappa", "ZT"):
        pairs = sample.loc[sample["tepname"] == name, ["Temperature", "tepvalue"]]
        points = pairs.to_numpy(dtype=float)
        if not len(points) or not np.isfinite(points).all():
            return None
        curves.append(Curve(points))
    return Material(*curves)
