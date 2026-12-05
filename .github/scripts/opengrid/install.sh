#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y openscad xvfb xauth libgl1-mesa-dri python3-pil

library_dir="$RUNNER_TEMP/openscad-libraries"
mkdir -p "$library_dir/BOSL2"
git -C "$library_dir/BOSL2" init
git -C "$library_dir/BOSL2" fetch --depth 1 https://github.com/BelfrySCAD/BOSL2.git 8158a70535ac09fd6d84235a168610f941e10217
git -C "$library_dir/BOSL2" checkout --detach FETCH_HEAD
echo "OPENSCADPATH=$library_dir" >> "$GITHUB_ENV"
