"""Generate and check the enclosure for the handset adapter and mated digital/audio stack.

Run with Debian FreeCAD's Python module on PYTHONPATH. Dimensions in mm.
"""
import argparse
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

v = App.Vector
width, depth = 164.0, 94.0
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


stack_offset = v(32.0, 77.0, 8.0)
stack_rests = [(83.21, -70.90), (115.60, -70.90), (115.60, -38.51)]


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
    # Three support points avoid underside components, the RF area and J2.
    for ref_x, ref_y in stack_rests:
        x, y = ref_x + stack_offset.x, ref_y + stack_offset.y
        base = base.fuse(cylinder(x, y, base_floor, 1.0, stack_offset.z - base_floor))
        # Leave 0.25 mm clearance over a 1.6 mm board for the anti-lift stops.
        tip = stack_offset.z + 1.85
        lid = lid.fuse(cylinder(x, y, tip, 1.0, 21 - tip))
        lid = lid.fuse(cylinder(x, y, 21, 2.5, base_height - 21))
    # Edge stops locate the core without a metal screw near its antenna.
    for x,y,dx,dy in [(111.0,11,1.55,5),(111.0,32,1.55,5),
                       (150.3,36,1.6,3),(144,41.20,4,1.5),(120,2.4,5,1.0)]:
        base = base.fuse(box(x, y, base_floor, dx, dy, 7.6))
    # USB-C service access. Field screw terminals remain under the lid.
    base = base.cut(box(125.5, -0.5, 8.2, 13.0, wall+1, 6.5))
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


def fit_assemblies(base, lid, assembly_root):
    adapter = Part.read(str(assembly_root / "handset_adapter/assembly.step"))
    adapter.translate(v(board_x, board_y + pcb_depth, base_floor + standoff_height))
    core = Part.read(str(assembly_root / "core_board/assembly.step"))
    audio = Part.read(str(assembly_root / "extension_audio/assembly.step"))
    # J4 pins 1/2/8 map to core 13/11/14. Flip component faces together.
    # Nominal 6.3 mm mating height; connector tolerance is a physical gate.
    audio.rotate(v(0,0,0), v(0,1,0), 180)
    audio.translate(v(195.71, 5.285, 9.49))
    core.translate(stack_offset)
    audio.translate(stack_offset)
    def overlaps(a,b):
        return a.BoundBox.intersect(b.BoundBox) and a.common(b).Volume > 0.005
    def in_mating_header(s):
        bb = s.BoundBox
        return (89+stack_offset.x <= bb.XMin and bb.XMax <= 107+stack_offset.x and
                -66+stack_offset.y <= bb.YMin and bb.YMax <= -56+stack_offset.y and
                bb.ZMin >= stack_offset.z + 1.50 and bb.ZMax <= stack_offset.z + 8.0)
    core_parts, audio_parts = core.Solids, audio.Solids
    for part in core_parts:
        for other in audio_parts:
            if in_mating_header(part) and in_mating_header(other):
                continue
            if overlaps(part,other):
                raise ValueError(f"Digital stack interference: {part.BoundBox}, {other.BoundBox}")
    for name, assembly in [("adapter",adapter),("core",core),("audio",audio)]:
        for solid in assembly.Solids:
            for housing in (base,lid):
                if overlaps(solid,housing):
                    raise ValueError(f"{name} intersects enclosure at {solid.BoundBox}")
    print("Three populated STEP boards fit. Nominal J4 mating volume excluded.")


def export(output, assembly_root):
    output.mkdir(parents=True, exist_ok=False)
    doc = App.newDocument("HandsetAdapter")
    base, lid = enclosure()
    if assembly_root:
        fit_assemblies(base, lid, assembly_root)
    for name, solid in zip(("Base", "Lid"), (base, lid)):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = solid
        Part.export([obj], str(output / (name.lower() + ".step")))
        # Orient both STL files flat on the printer bed.
        print_shape = solid.copy()
        if name == "Lid":
            print_shape.rotate(v(0,0,0), v(1,0,0), 180)
            print_shape.translate(v(0, depth, base_height+lid_thickness))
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
    parser.add_argument("--assembly",type=Path,help="directory containing all three KiCad STEP exports")
    args=parser.parse_args()
    export(args.output, args.assembly)
