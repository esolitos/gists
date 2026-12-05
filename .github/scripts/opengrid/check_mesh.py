"""Check STL edge incidence and screw placement for the openGrid 2 × 6 fixtures."""

from collections import Counter
from math import isclose
from pathlib import Path
from sys import argv


def covers_point(triangle, x, y):
    """Check whether the point lies inside a triangle projected onto XY."""
    signs = [
        (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        for (ax, ay, _), (bx, by, _) in zip(triangle, triangle[1:] + triangle[:1])
    ]
    return all(sign > 0 for sign in signs) or all(sign < 0 for sign in signs)


def check_edges(faces):
    edges = Counter(
        tuple(sorted(edge)) for a, b, c in faces for edge in ((a, b), (b, c), (c, a))
    )
    assert set(edges.values()) == {2}, Counter(edges.values())


def check_holes(faces, expected_holes):
    # Probe just off center to avoid rays that pass through triangle edges.
    holes = [
        row
        for row, y in enumerate((56, 28, 0, -28, -56), start=1)
        if not any(covers_point(face, 0.13, y + 0.27) for face in faces)
    ]
    assert holes == expected_holes, f"Expected holes at rows {expected_holes}, got {holes}"
    print(f"Closed mesh with through-holes at internal rows {holes}")


def check_lite_stack(faces, expected_holes):
    tolerance = 0.0001
    expected_ranges = [(0, 4), (4.01, 4.39), (4.4, 8.4), (8.41, 8.79), (8.8, 12.8)]
    checked_faces = 0
    for index, (low, high) in enumerate(expected_ranges):
        part = [
            face for face in faces
            if all(low - tolerance <= z <= high + tolerance for _, _, z in face)
        ]
        assert part, f"Missing stack body at Z {low}–{high} mm"
        check_edges(part)
        axes = list(zip(*(vertex for face in part for vertex in face)))
        z_values = axes[2]
        assert isclose(min(z_values), low, abs_tol=tolerance), min(z_values)
        assert isclose(max(z_values), high, abs_tol=tolerance), max(z_values)
        checked_faces += len(part)
        if index % 2 == 0:
            for values, half_width in zip(axes, (28, 84)):
                assert isclose(min(values), -half_width, abs_tol=tolerance), min(values)
                assert isclose(max(values), half_width, abs_tol=tolerance), max(values)
            check_holes(part, expected_holes)

    assert checked_faces == len(faces), "Found stack geometry outside the expected bodies"
    print("Verified the three tiles and two separators at the expected Z positions")


vertices = [
    tuple(map(float, line.split()[1:]))
    for line in Path(argv[1]).read_text().splitlines()
    if line.lstrip().startswith("vertex ")
]
assert vertices and len(vertices) % 3 == 0
faces = list(zip(vertices[::3], vertices[1::3], vertices[2::3]))
expected_holes = list(map(int, argv[2].split()))
if "--lite-stack" in argv[3:]:
    check_lite_stack(faces, expected_holes)
else:
    check_edges(faces)
    check_holes(faces, expected_holes)
