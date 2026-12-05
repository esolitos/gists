# openGrid Lite 2 × 6

The board measures 56 × 168 × 4 mm with a 28 mm tile pitch. The two countersunk mounting holes are 112 mm apart along the centerline, at the first and fifth internal intersections. The nominal through-hole diameter is 4.1 mm and the head recess diameter is 7.2 mm.

Open `openGrid.scad` and select **Lite 2x6** in the OpenSCAD Customizer. The preset sets **Screw Mounting** to **By Row and Column**, **Screw Every X Rows** to **4**, and **Screw Every X Columns** to **1**.

Use OpenSCAD with BOSL2 installed in its library directory. From the repository root, open the source and press F5 to preview, or regenerate and inspect the STL with the following commands. The last command uses the OrcaSlicer Flatpak.

```sh
openscad 3d-print/openscad/openGrid/openGrid.scad
openscad --hardwarnings --export-format asciistl \
  -p 3d-print/openscad/openGrid/openGrid.json -P 'Lite 2x6' \
  -o 3d-print/openscad/openGrid/openGrid-lite-2x6.stl \
  3d-print/openscad/openGrid/openGrid.scad
model="$PWD/3d-print/openscad/openGrid/openGrid-lite-2x6.stl"
check_dir=$(mktemp -d /tmp/opengrid-slicer.XXXXXX)
flatpak run --filesystem="$PWD:ro" --filesystem="$check_dir" \
  com.orcaslicer.OrcaSlicer --outputdir "$check_dir" --info "$model"
```

The STL lies flat in the XY plane with the screw heads facing up. OpenSCAD preview and render passed, and OrcaSlicer loaded the STL as one manifold part. Physical print and screw fit are untested.
