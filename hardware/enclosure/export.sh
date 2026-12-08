#!/bin/bash
# Export printable parts of the enclosure to hardware/enclosure/stl/.
#
#   export.sh [--split] [part...] [-D name=value...]
#
# Without parts: the parts for a 220+ mm bed (one-piece body and tray), the
# logo's diffuser and light box, and the test templates. --split adds the
# split body and tray for 180 mm beds (body_left/right, tray_left/right,
# tray_splice). -D options go to OpenSCAD, e.g.: export.sh -D glass_front_z=40
set -Eeuo pipefail
cd "$(dirname "$0")"

parts=()
defines=()
split=0
while (($#)); do
  case "$1" in
    --split) split=1 ;;
    -D) defines+=(-D "$2"); shift ;;
    -D*) defines+=("$1") ;;
    *) parts+=("$1") ;;
  esac
  shift
done
if ((${#parts[@]} == 0)); then
  parts=(body tray tongue sw1_pin logo_diffuser logo_lightbox
         template_rim template_board template_display)
fi
if ((split)); then
  parts+=(body_left body_right tray_left tray_right tray_splice)
fi

mkdir -p stl
for p in "${parts[@]}"; do
  echo "exporting ${p}"
  openscad -q -o "stl/${p}.stl" -D "part=\"${p}\"" "${defines[@]}" decksmithos-enclosure.scad
done
