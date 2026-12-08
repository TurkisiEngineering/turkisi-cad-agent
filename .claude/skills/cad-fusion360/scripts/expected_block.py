#!/usr/bin/env python3
"""Expected bounding box and volume of a block with one through hole.

Usage:  python expected_block.py [L W H D]     (mm; default 40 30 10 8)

Prints the numbers in mm and in cm (the unit fusion360-mcp-server tools use),
so the agent can compare get_bounding_box and get_physical_properties
results with a hand calculation. Standard library only, touches nothing.
"""
from __future__ import annotations

import math
import sys


def main() -> int:
    args = [float(x) for x in sys.argv[1:]] or [40.0, 30.0, 10.0, 8.0]
    if len(args) != 4 or min(args) <= 0:
        print(__doc__)
        return 2
    L, W, H, D = args
    if D >= min(L, W):
        print("hole diameter must be smaller than the block width and length")
        return 2
    block = L * W * H
    hole = math.pi * (D / 2) ** 2 * H
    part = block - hole
    print(f"block {L:g} x {W:g} x {H:g} mm, through hole D{D:g} mm")
    print(f"{'quantity':<14}{'mm':>16}{'cm (tool unit)':>20}")
    print(f"{'bbox size':<14}{f'{L:g}, {W:g}, {H:g}':>16}{f'{L/10:g}, {W/10:g}, {H/10:g}':>20}")
    print(f"{'block volume':<14}{block:>16.2f}{block/1000:>20.5f}")
    print(f"{'hole volume':<14}{hole:>16.2f}{hole/1000:>20.5f}")
    print(f"{'part volume':<14}{part:>16.2f}{part/1000:>20.5f}")
    print("tool inputs: draw_rectangle width=%g height=%g, extrude height=%g, create_hole diameter=%g"
          % (L / 10, W / 10, H / 10, D / 10))
    return 0


if __name__ == "__main__":
    sys.exit(main())
