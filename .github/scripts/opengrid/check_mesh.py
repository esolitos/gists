"""Check STL edge incidence and screw placement for the openGrid 2 × 6 fixtures."""

from collections import Counter
from pathlib import Path
from sys import argv


def covers_point(triangle, x, y):
    """Check whether the point lies inside a triangle projected onto XY."""
    signs = [
        (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        for (ax, ay, _), (bx, by, _) in zip(triangle, triangle[1:] + triangle[:1])
    ]
    return all(sign > 0 for sign in signs) or all(sign < 0 for sign in signs)


vertices = [
    tuple(map(float, line.split()[1:]))
    for line in Path(argv[1]).read_text().splitlines()
    if line.lstrip().startswith("vertex ")
]
assert vertices and len(vertices) % 3 == 0
faces = list(zip(vertices[::3], vertices[1::3], vertices[2::3]))
edges = Counter(
    tuple(sorted(edge)) for a, b, c in faces for edge in ((a, b), (b, c), (c, a))
)
assert set(edges.values()) == {2}, Counter(edges.values())

# Probe just off center to avoid rays that pass through triangle edges.
holes = [
    row
    for row, y in enumerate((56, 28, 0, -28, -56), start=1)
    if not any(covers_point(face, 0.13, y + 0.27) for face in faces)
]
expected_holes = list(map(int, argv[2].split()))
assert holes == expected_holes, f"Expected holes at rows {expected_holes}, got {holes}"
print(f"Closed mesh with through-holes at internal rows {holes}")
