"""Original CAD transfer fixture. Rebuild with CadQuery 2.8, units mm. Visual demo only."""
import argparse
import math
from pathlib import Path

import cadquery as cq


def wheel(teeth, phase):
    # Sample an involute flank on both sides of each tooth. Relief at the root.
    pitch = teeth
    base = pitch * math.cos(math.radians(20))
    outer = pitch + 1.9
    root = pitch - 2.5
    points = []

    def involute(r):
        t = math.sqrt(max(0, (r / base) ** 2 - 1))
        return t - math.atan(t)

    half = math.pi * 0.48 / teeth + involute(pitch)
    for tooth in range(teeth):
        angle = (tooth + phase) * math.tau / teeth
        for side in (-1, 1):
            radii = [root] + [base + (outer - base) * i / 4 for i in range(5)]
            for radius in radii[::-side]:
                a = angle + side * (half - involute(radius))
                points.append((radius * math.cos(a), radius * math.sin(a)))
    body = cq.Workplane().polyline(points).close().extrude(9)
    body = body.faces(">Z").workplane().hole(17)
    body = body.faces(">Z").workplane().polarArray(
        23 if teeth == 36 else 15, 0, 360, 6
    ).hole(12 if teeth == 36 else 6)
    return body.faces(">Z or <Z").edges().chamfer(0.25)


def ring(r, hole, h, bevel=0.25):
    return cq.Workplane().circle(r).circle(hole).extrude(h).edges("%CIRCLE").chamfer(bevel)


def cap(r, depth):
    stud = cq.Workplane().circle(r).extrude(depth).edges(">Z").chamfer(0.45)
    return stud.faces(">Z").workplane().polygon(6, r * 1.05).cutBlind(-depth * .65)


def base(z, height):
    return (cq.Workplane(origin=(0, 0, z)).box(150, 100, height, centered=(True, True, False))
            .edges("|Z").fillet(14).edges("#Z").chamfer(.7))


def build():
    product = cq.Assembly(name="Drive")

    def add(name, part, x=0, y=0, z=0):
        product.add(part, name=name, loc=cq.Location((x, y, z)))

    corners = [(x, y) for x in (-62, 62) for y in (-37, 37)]
    add("Sole", base(0, 5))
    add("Trim", base(5, 2))
    add("Housing", base(7, 11).faces(">Z").workplane().pushPoints(corners).cboreHole(6, 12, 4))
    for i, (x, y) in enumerate(corners):
        add(f"Fastener{i}", cap(5, 4), x, y, 14)
    for tag, x, n, phase in (("Input", -24, 36, 0), ("Output", 36, 24, .5)):
        add(tag + "Hub", ring(16, 6, 3), x, 0, 18)
        add(tag + "Wheel", wheel(n, phase), x, 0, 21)
        add(tag + "Shaft", ring(8.45, 5, 9), x, 0, 21)
        add(tag + "Race", ring(10.5, 5, 1.8), x, 0, 30)
        add(tag + "Seal", ring(8, 5.6, 0.8, .12), x, 0, 31.8)
        add(tag + "Bolt", cap(5.5, 3.5), x, 0, 31.8)
    return product


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    folder = parser.parse_args().directory
    folder.mkdir(parents=True, exist_ok=False)
    build().export(str(folder / "drive-r1.step"))
