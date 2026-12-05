#!/usr/bin/env bash
set -euo pipefail

mode="$1"
expected_holes="$2"
output_dir="$(realpath "$3")"
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$script_dir/../../../3d-print/openscad/openGrid"

mesh_options=()
case "$mode" in
  row-column) options=(-p openGrid.json -P 'Lite 2x6') ;;
  custom) options=(-D 'Screw_Mounting="Custom"' -D 'Screw_Custom_Positions="10001"') ;;
  no-screws) options=(-D 'Screw_Mounting="None"') ;;
  full-everywhere) options=(-D 'Full_or_Lite="Full"' -D 'Screw_Mounting="Everywhere"') ;;
  lite-stack)
    options=(-p openGrid.json -P 'Lite 2x6 Stack')
    mesh_options=(--lite-stack)
    ;;
  *) printf 'Unknown openGrid mode: %s\n' "$mode" >&2; exit 1 ;;
esac

mkdir -p "$output_dir"

run_openscad() {
  local log="$1"
  shift
  # OpenSCAD can return success even when it reports a preview mesh error.
  if ! openscad --hardwarnings "${options[@]}" "$@" openGrid.scad >"$log" 2>&1 ||
      grep -Eq '^[[:space:]]*(ERROR|WARNING):' "$log"; then
    cat "$log" >&2
    return 1
  fi
}

run_openscad "$output_dir/preview.log" --preview --imgsize=320,480 -o "$output_dir/preview.png"
test -s "$output_dir/preview.png"
run_openscad "$output_dir/render.log" --export-format asciistl -o "$output_dir/openGrid.stl"
python3 "$script_dir/check_mesh.py" "$output_dir/openGrid.stl" "$expected_holes" "${mesh_options[@]}"

run_openscad "$output_dir/image.log" --render --imgsize=800,800 --projection=o \
  --camera=0,0,2,25,0,22,550 -o "$output_dir/openGrid-$mode.png"
