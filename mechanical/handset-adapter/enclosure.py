"""Generate and check the enclosure for the 88 × 70 mm handset adapter.

Run with Debian FreeCAD's Python module on PYTHONPATH. Dimensions in mm.
"""
import argparse
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

v = App.Vector
width, depth = 112.0, 94.0
wall, base_floor, lid_thickness = 2.4, 2.4, 2.4
base_height = 37.0
pcb_width, pcb_depth, pcb_thickness = 88.0, 70.0, 1.6
board_x, board_y, standoff_height = 12.0, 12.0, 5.0
pcb_mounts = [(board_x + x, board_y + y) for x in (3.5, 84.5) for y in (3.5, 66.5)]
lid_mounts = [(x, y) for x in (6.0, width - 6.0) for y in (6.0, depth - 6.0)]


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, v(x, y, z))


def cylinder(x, y, z, radius, height):
    return Part.makeCylinder(radius, height, v(x, y, z))


def enclosure():
    base = box(0, 0, 0, width, depth, base_height).cut(
        box(wall, wall, base_floor, width - 2*wall, depth - 2*wall, base_height))
    lid = box(0, 0, base_height, width, depth, lid_thickness)
    for x, y in lid_mounts:
        base = base.fuse(cylinder(x, y, base_floor, 4.5, base_height - base_floor))
        base = base.cut(cylinder(x, y, base_height - 10, 1.25, 11))
        lid = lid.cut(cylinder(x, y, base_height - 0.1, 1.65, lid_thickness + 0.2))
    for x, y in pcb_mounts:
        base = base.fuse(cylinder(x, y, base_floor, 3.2, standoff_height))
        base = base.cut(cylinder(x, y, base_floor + 0.6, 1.05, standoff_height))
    # Opposite cable entries for isolated logic and handset harnesses.
    # Slots in integral interior pads accept 2.5 mm cable ties.
    for x, y, inner_y in [(29, -1, 5), (79, depth - wall - 1, depth - 9)]:
        base = base.cut(box(x - 9, y, 10, 18, wall + 2, 8))
        bridge = box(x - 6, inner_y, base_floor, 12, 4, 4.5)
        bridge = bridge.cut(box(x-3.5, inner_y-0.1, base_floor, 7, 4.2, 2.4))
        base = base.fuse(bridge)
    base, lid = base.removeSplitter(), lid.removeSplitter()
    board_bottom = base_floor + standoff_height
    # The envelope checks tall components and the mated harness. The physical
    # bend radius and exact component heights must be checked with samples.
    population = box(board_x, board_y, board_bottom + 0.02,
                     pcb_width, pcb_depth, pcb_thickness + 22)
    for solid in (base, lid):
        assert solid.isValid() and len(solid.Solids) == 1
        assert solid.common(population).Volume < 1e-5
    assert base.common(lid).Volume < 1e-5
    return base, lid


def export(output):
    output.mkdir(parents=True, exist_ok=False)
    doc = App.newDocument("HandsetAdapter")
    for name, solid in zip(("Base", "Lid"), enclosure()):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = solid
        Part.export([obj], str(output / (name.lower() + ".step")))
        # Orient both STL files flat on the printer bed.
        print_shape = solid.copy()
        if name == "Lid":
            print_shape.translate(v(0, 0, -base_height))
        mesh = MeshPart.meshFromShape(Shape=print_shape, LinearDeflection=0.08,
                                      AngularDeflection=0.2, Relative=False)
        assert mesh.isSolid()
        mesh.write(str(output / (name.lower() + ".stl")))
    doc.recompute()
    doc.saveAs(str(output / "handset-adapter.FCStd"))
    print(f"Case {width:g} x {depth:g} x {base_height + lid_thickness:g} mm; "
          f"clearance above 22 mm population: {base_height-base_floor-standoff_height-pcb_thickness-22:.1f} mm")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
