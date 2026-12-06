# openGrid Boardgames snap

The editable FreeCAD model, `OpenGrid-Snap-Boardgames-Raised-Rod-Seats.FCStd`, contains a shared sketch and two linked parts. One part is solid and the other has three 6 mm through-holes. Use your local copy of the model as input.

## Adjust the model

Open the file in FreeCAD 1.1.4 or a compatible version. Select **Parameters** in the model tree and edit the values in the **Data** tab. Dimensions use millimetres.

| Parameter | What it controls |
| --- | --- |
| From Bottom | Raises the U and its through-holes from the bottom position |
| U Height | Moves the top edge relative to where the sides meet the lower curve |
| Rod Seat Width | Sets the diameter of the round rod seat |
| Clip Tightening | Narrows the opening across both straight walls |
| Rod Center Height | Moves the outer seats within the U |
| Center Seat Drop | Sets how far the middle seat sits below the outer seats |
| Part Gap | Sets the spacing between the two variants |

## Export and validate

The script uses FreeCAD's Python and Mesh modules. From the repository root on Linux, use the bundled Python in the FreeCAD AppImage. Set both paths to your local files.

```sh
freecad_appimage=/absolute/path/to/FreeCAD.AppImage
model=/absolute/path/to/OpenGrid-Snap-Boardgames-Raised-Rod-Seats.FCStd
export_dir=$(mktemp -d)

"$freecad_appimage" python 3d-print/freecad/opengrid-boardgames/export_variants.py \
  "$model" "$export_dir/openGrid-boardgames-pair.stl"
```

The script recomputes the source and checks that each requested variant is one valid solid before exporting. To export one part, append `--variant no-holes` or `--variant with-holes`.

Open the STL in your slicer and check that the pair contains two separate parts. In OrcaSlicer with the Flatpak installed, inspect it with this command.

```sh
(
  cd "$export_dir" &&
    flatpak run --filesystem="$export_dir:ro" com.orcaslicer.OrcaSlicer \
      --info "$export_dir/openGrid-boardgames-pair.stl"
)
```
