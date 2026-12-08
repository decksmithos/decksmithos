#!/usr/bin/env python3
"""Find the letters' counters (closed inner shapes: D, e, O) in the SVG that
OpenSCAD exports from logo-src.scad (stage "text") and write bridges.scad: two
thin bridges per counter, at its lower left and lower right corners, down and
outwards at 45 degrees across the stroke. A small counter (the e's eye) gets
one vertical bridge in the middle of its lower edge instead: diagonals would
cut most of the letter away. Cut through a wall, a letter
would drop its counter; the bridges hold it. The body prints standing, so the
bridges print as 45 degree overhangs and the counter's lower edge is a short
bridge between them.

    make-bridges.py text.svg > bridges.scad
"""
import math
import re
import sys

BRIDGE_W = 1.0      # mm (2-3 lines of a 0.4 mm nozzle)
INTO = 0.8          # how far a bridge reaches into the counter
SMALL = 2.5         # a counter narrower or lower than this gets one bridge
PAST = 0.6          # how far it reaches past the stroke, into the wall around


def contours(svg):
    d = re.search(r'<path d="([^"]*)"', svg, re.S).group(1)
    out = []
    for sub in re.split(r'M', d)[1:]:
        pts = [(float(x), -float(y)) for x, y in re.findall(r'(-?[\d.e+-]+),(-?[\d.e+-]+)', sub)]
        if len(pts) >= 3:
            out.append(pts)
    return out


def inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def ink(pt, polys):
    """Inside the letters (even-odd: counters are holes)."""
    return sum(inside(pt, q) for q in polys) % 2 == 1


def stroke_exit(p, d, polys):
    """Distance from p along d until the stroke is crossed."""
    t, entered = 0.05, False
    while t < 15:
        on = ink((p[0] + d[0] * t, p[1] + d[1] * t), polys)
        if on:
            entered = True
        elif entered:
            return t
        t += 0.05
    raise SystemExit(f"make-bridges: no stroke crossed from {p}")


def bridge(p, d, length):
    dx, dy = d
    nx, ny = -dy * BRIDGE_W / 2, dx * BRIDGE_W / 2
    a = (p[0] - dx * INTO, p[1] - dy * INTO)
    b = (p[0] + dx * length, p[1] + dy * length)
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def main():
    polys = contours(open(sys.argv[1]).read())
    counters = [p for p in polys if sum(inside(p[0], q) for q in polys if q is not p) % 2 == 1]
    r = 1 / math.sqrt(2)
    print("// Written by make-bridges.py from the letters of logo-src.scad: do not edit.")
    print(f"// {len(counters)} counters")
    print("module bridges2d() {")
    for c in counters:
        xs = [q[0] for q in c]
        ys = [q[1] for q in c]
        if min(max(xs) - min(xs), max(ys) - min(ys)) < SMALL:
            mx = (min(xs) + max(xs)) / 2
            p = (mx, min(ys))
            d = (0.0, -1.0)
            length = stroke_exit(p, d, polys) + PAST
            pts = ", ".join(f"[{x:.3f}, {y:.3f}]" for x, y in bridge(p, d, length))
            print(f"    polygon([{pts}]);")
            continue
        for d in ((-r, -r), (r, -r)):
            # the counter's corner furthest in direction d
            p = max(c, key=lambda q: q[0] * d[0] + q[1] * d[1])
            length = stroke_exit(p, d, polys) + PAST
            pts = ", ".join(f"[{x:.3f}, {y:.3f}]" for x, y in bridge(p, d, length))
            print(f"    polygon([{pts}]);")
    print("}")


if __name__ == "__main__":
    main()
