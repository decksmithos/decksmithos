#!/usr/bin/env python3
"""Turn the logo SVG exported by OpenSCAD into logo.scad: module logo2d(), one
polygon with all its outlines (holes by even-odd), centred on its bounding
box, plus logo_size. SVG import in OpenSCAD 2021.01 places a shape at an
offset that depends on the file; a polygon has no such surprises.

    svg2scad.py logo.svg > logo.scad
"""
import re
import sys

svg = open(sys.argv[1]).read()
d = re.search(r'<path d="([^"]*)"', svg, re.S).group(1)
paths = []
for sub in re.split(r'M', d)[1:]:
    pts = [(float(x), -float(y)) for x, y in re.findall(r'(-?[\d.e+-]+),(-?[\d.e+-]+)', sub)]
    if len(pts) >= 3:
        paths.append(pts)
xs = [p[0] for path in paths for p in path]
ys = [p[1] for path in paths for p in path]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
points, idx = [], []
for path in paths:
    idx.append(list(range(len(points), len(points) + len(path))))
    points += [(x - cx, y - cy) for x, y in path]
print("// Written by logo/make-logo.sh from logo-src.scad: do not edit.")
print(f"logo_size = [{max(xs) - min(xs):.2f}, {max(ys) - min(ys):.2f}];")
print("module logo2d() { polygon(points = [")
for i in range(0, len(points), 6):
    print("    " + ", ".join(f"[{x:.3f}, {y:.3f}]" for x, y in points[i:i + 6]) + ",")
print("], paths = [")
for p in idx:
    print(f"    [for (i = [{p[0]} : {p[-1]}]) i],")
print("]); }")
