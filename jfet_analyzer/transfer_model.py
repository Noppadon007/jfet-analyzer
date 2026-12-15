"""Transfer Model: the single source of JFET current equations and regions.

Preconditions are handled by the Validation module and are not repeated here:
- IDSS > 0 (mA)
- VP < 0 (V, n-channel VGS(off))
- VDS >= 0 (V)
- VGS is a number (V)

This module is pure data: it never prints and never plots.
"""

from __future__ import annotations

from typing import Iterator, List, NamedTuple, Optional, Sequence, Tuple

REGION_CUTOFF = "cutoff"
REGION_TRIODE = "triode"
REGION_SATURATION = "saturation"


class CurvePoint(NamedTuple):
    vgs: float
    id_ma: float


class OperatingPoint(NamedTuple):
    vgs: float
    vds: float
    id_ma: float
    region: str
    notices: Tuple[str, ...]


def _linspace(start: float, stop: float, steps: int) -> List[float]:
    if steps < 2:
        raise ValueError("steps must be >= 2")
    span = stop - start
    return [start + span * i / (steps - 1) for i in range(steps)]


def classify_region(vgs: float, vds: float, vp: float) -> str:
    """Cutoff is checked first so the triode formula never sees VGS <= VP."""
    if vgs <= vp:
        return REGION_CUTOFF
    if vds >= vgs - vp:
        return REGION_SATURATION
    return REGION_TRIODE


def saturation_current(idss: float, vp: float, vgs: float) -> float:
    ratio = 1.0 - vgs / vp
    return idss * ratio * ratio


def triode_current(idss: float, vp: float, vgs: float, vds: float) -> float:
    return (idss / (vp * vp)) * (2.0 * (vgs - vp) * vds - vds * vds)


def _notices(vgs: float, vds: float, vp: float, region: str) -> Tuple[str, ...]:
    result: List[str] = []
    if region == REGION_CUTOFF:
        result.append("cutoff: ID = 0")
    vgd = vgs - vds
    if vgs >= 0.5 or vgd > 0.0:
        result.append("gate junction forward-biased: square-law model not valid")
    elif vgs > 0.0:
        result.append("VGS > 0: outside datasheet range")
    return tuple(result)


def operating_point(idss: float, vp: float, vgs: float, vds: float) -> OperatingPoint:
    """Compute ID and region for one requested (VGS, VDS) pair."""
    region = classify_region(vgs, vds, vp)
    if region == REGION_CUTOFF:
        current = 0.0
    elif region == REGION_SATURATION:
        current = saturation_current(idss, vp, vgs)
    else:
        current = triode_current(idss, vp, vgs, vds)
    return OperatingPoint(vgs, vds, current, region, _notices(vgs, vds, vp, region))


def transfer_curve(
    idss: float,
    vp: float,
    steps: int = 101,
    vgs_start: Optional[float] = None,
    vgs_stop: float = 0.0,
) -> Tuple[CurvePoint, ...]:
    """Saturation-only ID vs VGS from VP to 0, including both endpoints."""
    start = vp if vgs_start is None else vgs_start
    points: List[CurvePoint] = []
    for vgs in _linspace(start, vgs_stop, steps):
        current = 0.0 if vgs <= vp else saturation_current(idss, vp, vgs)
        points.append(CurvePoint(vgs, current))
    return tuple(points)


def output_curves(
    idss: float,
    vp: float,
    vgs_values: Optional[Sequence[float]] = None,
    vds_max: Optional[float] = None,
    vds_steps: int = 101,
    requested_vds: float = 0.0,
) -> Iterator[Tuple[float, Tuple[OperatingPoint, ...]]]:
    """Yield (VGS, points) with VDS from 0 up to VDS_max.

    Default VGS set is 0 down to VP (6 curves, endpoints included).
    Default VDS_max is max(requested_vds, 1.2 * |VP|) so saturation is visible.
    """
    if vgs_values is None:
        count = 6
        vgs_values = tuple(vp * i / (count - 1) for i in range(count))
    if vds_max is None:
        vds_max = max(requested_vds, 1.2 * abs(vp))
    vds_values = _linspace(0.0, vds_max, vds_steps)
    for vgs in vgs_values:
        points = tuple(operating_point(idss, vp, vgs, vds) for vds in vds_values)
        yield vgs, points
