"""Compare an OpenSCAD render with its checked-in PNG reference."""

from pathlib import Path
from sys import argv

from PIL import Image, ImageChops, ImageFilter


# Smooth small compression and antialiasing artifacts around edges before comparing.
EDGE_BLUR = ImageFilter.GaussianBlur(0.75)
CHANNEL_TOLERANCE = 24
MAX_CHANGED_FRACTION = 0.005

baseline_path, render_path, diff_path = map(Path, argv[1:])
with Image.open(baseline_path) as baseline_file, Image.open(render_path) as render_file:
    baseline = baseline_file.convert("RGB")
    render = render_file.convert("RGB")

if baseline.size != render.size:
    raise SystemExit(f"Expected image dimensions {baseline.size}, got {render.size}")

red, green, blue = ImageChops.difference(
    baseline.filter(EDGE_BLUR), render.filter(EDGE_BLUR)
).split()
max_delta = ImageChops.lighter(ImageChops.lighter(red, green), blue)
changed_pixels = sum(max_delta.histogram()[CHANNEL_TOLERANCE + 1 :])
width, height = render.size
changed_fraction = changed_pixels / (width * height)

print(
    f"{changed_fraction:.3%} of pixels differ by more than {CHANNEL_TOLERANCE} "
    f"in any RGB channel (limit {MAX_CHANGED_FRACTION:.2%})."
)
if changed_fraction > MAX_CHANGED_FRACTION:
    max_delta.point(lambda value: min(255, value * 4)).save(diff_path)
    raise SystemExit(f"Render differs from its reference. Difference image: {diff_path}")
