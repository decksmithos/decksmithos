#!/usr/bin/env bash
# Regenerate logo.scad (the enclosure's back-wall logo, included by
# ../decksmithos-enclosure.scad) and logo.svg (the same, to look at) from
# logo-src.scad. Needs OpenSCAD, Python 3 and the Quicksand font
# (fonts-quicksand). Both are committed, so the enclosure does not need the font.
set -Eeuo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
tmp="$(mktemp -d)"
trap 'rm -rf "${tmp}"' EXIT
[[ -n "$(fc-list 'Quicksand:style=Bold')" ]] || { echo "make-logo: the Quicksand font is missing" >&2; exit 1; }
echo 'module bridges2d() {}' > bridges.scad
openscad -q -D 'stage="text"' -o "${tmp}/text.svg" logo-src.scad
python3 make-bridges.py "${tmp}/text.svg" > "${tmp}/bridges.scad"
mv "${tmp}/bridges.scad" bridges.scad
openscad -q -D 'stage="final"' -o logo.svg logo-src.scad
python3 svg2scad.py logo.svg > logo.scad
echo "make-logo: $(grep '^logo_size' logo.scad)"
