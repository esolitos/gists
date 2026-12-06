"""Validate and export the linked variants from the Boardgames FreeCAD model."""

import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="Path to the editable .FCStd model")
    parser.add_argument("output", type=Path, help="Path for the exported .stl")
    parser.add_argument("--variant", choices=("both", "no-holes", "with-holes"), default="both")
    args = parser.parse_args()

    if not args.model.is_file() or args.model.suffix.lower() != ".fcstd":
        parser.error("model must be an existing .FCStd file")
    if args.output.suffix.lower() != ".stl":
        parser.error("output must have an .stl extension")
    if not args.output.parent.is_dir():
        parser.error("output directory must already exist")

    # The Linux AppImage bundles the CAD modules outside Python's default search path.
    if appdir := os.environ.get("APPDIR"):
        sys.path.append(str(Path(appdir) / "usr" / "lib"))
    try:
        import FreeCAD
        import Mesh
    except ImportError as error:
        parser.exit(1, f"Run this script with FreeCAD's Python environment: {error}\n")

    variants = {
        "both": ("NoHoles", "WithHoles"),
        "no-holes": ("NoHoles",),
        "with-holes": ("WithHoles",),
    }
    try:
        document = FreeCAD.openDocument(str(args.model.resolve()))
        try:
            document.recompute(None, True)
            invalid = [obj.Label for obj in document.Objects if "Invalid" in obj.State]
            if invalid:
                raise ValueError(f"recompute failed for {', '.join(invalid)}")
            objects = [document.getObject(name) for name in variants[args.variant]]
            if any(obj is None for obj in objects):
                raise ValueError("model is missing a requested Boardgames variant")
            if "WithHoles" in variants[args.variant]:
                pocket = document.getObject("ThroughHoles")
                if pocket is None or pocket.Suppressed:
                    raise ValueError("the through-hole pocket must be enabled for the drilled variant")
            for obj in objects:
                shape = obj.Shape
                if shape.isNull() or not shape.isValid() or len(shape.Solids) != 1:
                    raise ValueError(f"{obj.Label} must be one valid solid")
            Mesh.export(objects, str(args.output.resolve()))
        finally:
            FreeCAD.closeDocument(document.Name)
    except (RuntimeError, ValueError, OSError) as error:
        parser.exit(1, f"Export failed: {error}\n")
    print(f"Exported {len(objects)} variant(s) to {args.output}")


if __name__ == "__main__":
    main()
