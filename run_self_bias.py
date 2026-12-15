"""Lab 5 Step 6 CLI: print the n-channel JFET self-bias Q-point.

Run: python run_self_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
Units: mA, kOhm, V (do not mix with A/Ohm).
"""

from __future__ import annotations

import argparse

from jfet_analyzer.self_bias import solve_self_bias


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="JFET DC self-bias Q-point")
    parser.add_argument("--vdd", type=float, required=True, help="VDD in V, > 0")
    parser.add_argument("--rd", type=float, required=True, help="RD in kOhm, >= 0")
    parser.add_argument("--rs", type=float, required=True, help="RS in kOhm, > 0")
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA, > 0")
    parser.add_argument("--vp", type=float, required=True, help="VGS(off) in V, < 0")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    q = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)

    print(f"VDD = {args.vdd:g} V, RD = {args.rd:g} kOhm, RS = {args.rs:g} kOhm")
    print(f"IDSS = {args.idss:g} mA, VP = {args.vp:g} V")
    print(f"IDQ  = {q.idq_ma:.4f} mA")
    print(f"VGSQ = {q.vgsq_v:.4f} V   (check -IDQ*RS = {-q.idq_ma * args.rs:.4f} V)")
    print(f"VDSQ = {q.vdsq_v:.4f} V")
    print(f"Status: {q.status}")
    for notice in q.notices:
        print(f"Notice: {notice}")


if __name__ == "__main__":
    main()
