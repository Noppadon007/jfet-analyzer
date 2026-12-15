"""Self-Bias Solver: DC Q-point of an n-channel JFET by bisection.

Units are kept consistent: ID in mA, resistances in kOhm, voltages in V.
With mA and kOhm, VGS = -ID * RS is already in volts.

The solver reuses the Transfer Model equation and selects the physical root
VP <= VGS <= 0. It never reports a Q-point as valid when the saturation
condition VDS >= VGS - VP fails.
"""

from __future__ import annotations

from typing import List, NamedTuple, Tuple

from .transfer_model import saturation_current

STATUS_SATURATION = "saturation (valid)"
STATUS_WARNING = "WARNING: model not applicable"


class QPoint(NamedTuple):
    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    status: str
    notices: Tuple[str, ...]


def _validate(vdd: float, rd: float, rs: float, idss: float, vp: float) -> None:
    if vdd <= 0:
        raise ValueError("VDD must be > 0 V")
    if rd < 0:
        raise ValueError("RD must be >= 0 kOhm")
    if rs <= 0:
        raise ValueError("RS must be > 0 kOhm")
    if idss <= 0:
        raise ValueError("IDSS must be > 0 mA")
    if vp >= 0:
        raise ValueError("VP must be < 0 V for an n-channel JFET")


def _residual(id_ma: float, idss: float, vp: float, rs: float) -> float:
    vgs = -id_ma * rs
    return saturation_current(idss, vp, vgs) - id_ma


def solve_self_bias(
    vdd: float,
    rd: float,
    rs: float,
    idss: float,
    vp: float,
    tol: float = 1e-9,
    max_iter: int = 200,
) -> QPoint:
    """Return the physical self-bias Q-point plus status and notices."""
    _validate(vdd, rd, rs, idss, vp)

    low = 0.0
    high = min(idss, -vp / rs)  # VGS >= VP means ID <= -VP/RS
    if _residual(low, idss, vp, rs) <= 0.0 or _residual(high, idss, vp, rs) >= 0.0:
        raise ValueError("no bracketed physical root; check the inputs")

    for _ in range(max_iter):
        mid = (low + high) / 2.0
        if _residual(mid, idss, vp, rs) > 0.0:
            low = mid
        else:
            high = mid
        if high - low < tol:
            break

    idq = (low + high) / 2.0
    vgsq = -idq * rs
    vdsq = vdd - idq * (rd + rs)

    notices: List[str] = []
    if vgsq < vp or vgsq > 0.0:
        notices.append("VGSQ outside VP <= VGS <= 0")
    if vdsq >= vgsq - vp:
        status = STATUS_SATURATION
    else:
        status = STATUS_WARNING
        notices.append(
            f"VDS {vdsq:.4f} V < VGS - VP {vgsq - vp:.4f} V: "
            "Shockley saturation model not applicable"
        )
    return QPoint(idq, vgsq, vdsq, status, tuple(notices))
