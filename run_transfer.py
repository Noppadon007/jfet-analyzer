"""Lab 5 Step 5 CLI: build and plot ONLY the JFET transfer characteristic.

Run: python run_transfer.py --idss 8 --vp -4 --steps 11
Units: IDSS and ID are mA; VP and VGS are V.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from jfet_analyzer.transfer_model import CurvePoint, transfer_curve


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="N-channel JFET transfer characteristic: ID (mA) vs VGS (V)"
    )
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA, must be > 0")
    parser.add_argument("--vp", type=float, required=True, help="VGS(off) in V, must be < 0")
    parser.add_argument("--steps", type=int, default=11, help="samples incl. endpoints, >= 2")
    parser.add_argument("--vgs-start", type=float, default=None, help="first VGS in V (default VP)")
    parser.add_argument("--vgs-stop", type=float, default=0.0, help="last VGS in V (default 0)")
    parser.add_argument(
        "--output", default="outputs/transfer_curve.png", help="path of the PNG plot"
    )
    return parser.parse_args()


def validate(
    idss: float,
    vp: float,
    steps: int,
    vgs_start: float | None,
    vgs_stop: float,
) -> None:
    if idss <= 0:
        raise ValueError("IDSS must be > 0 mA")
    if vp >= 0:
        raise ValueError("VP must be < 0 V for an n-channel JFET")
    if steps < 2:
        raise ValueError("steps must be >= 2")
    if vgs_stop > 0.0 or (vgs_start is not None and vgs_start > 0.0):
        raise ValueError("VGS > 0 is outside the scope of this lab")


def print_table(points: tuple[CurvePoint, ...]) -> None:
    print("VGS (V)\tID (mA)")
    for point in points:
        print(f"{point.vgs:+.2f}\t{point.id_ma:.4f}")


def plot(points: tuple[CurvePoint, ...], output: str, idss: float, vp: float) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit(
            "matplotlib not found. Install with: python -m pip install matplotlib"
        ) from exc

    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(
        [point.vgs for point in points],
        [point.id_ma for point in points],
        color="#07766e",
        linewidth=2,
    )
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title(f"JFET Transfer Characteristic - IDSS={idss:g} mA, VP={vp:g} V")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"Saved plot: {path}")


def main() -> None:
    args = parse_args()
    validate(args.idss, args.vp, args.steps, args.vgs_start, args.vgs_stop)
    points = transfer_curve(
        args.idss,
        args.vp,
        steps=args.steps,
        vgs_start=args.vgs_start,
        vgs_stop=args.vgs_stop,
    )
    print_table(points)
    plot(points, args.output, args.idss, args.vp)


if __name__ == "__main__":
    main()
