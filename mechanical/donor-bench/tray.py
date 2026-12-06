"""Build the separate open B0.1 bench tray and check against the populated STEP."""
import argparse
from pathlib import Path
import FreeCAD as App
import MeshPart
import Part

v = App.Vector


def export(output, board_path):
    output.mkdir(parents=True, exist_ok=False)
    tray = Part.makeBox(94, 78, 3)
    # PCB origin is (6, 10) on the tray. Bottom side clears the floor by 6 mm.
    for x in (9.5, 84.5):
        for y in (13.5, 64.5):
            tray = tray.fuse(Part.makeCylinder(3.0, 6, v(x,y,3)))
            tray = tray.cut(Part.makeCylinder(1.05, 6.5, v(x,y,3)))
    for x in (24, 66):
        for y in (3, 73):
            tray = tray.cut(Part.makeBox(8, 2.8, 4, v(x,y,-0.5)))
    tray = tray.removeSplitter()
    assert tray.isValid() and len(tray.Solids) == 1
    board = Part.read(str(board_path))
    board.translate(v(6,68,9))
    assert board.isValid() and len(board.Solids) >= 27
    for solid in board.Solids:
        if solid.BoundBox.intersect(tray.BoundBox) and solid.common(tray).Volume > 0.005:
            raise ValueError(f"Populated board intersects tray at {solid.BoundBox}")
    doc = App.newDocument("DonorBench")
    obj = doc.addObject("Part::Feature", "Tray")
    obj.Shape = tray
    doc.recompute()
    doc.saveAs(str(output/"bench-tray.FCStd"))
    Part.export([obj], str(output/"bench-tray.step"))
    mesh = MeshPart.meshFromShape(Shape=tray,LinearDeflection=.08,AngularDeflection=.2,Relative=False)
    assert mesh.isSolid()
    mesh.write(str(output/"bench-tray.stl"))
    print(f"94 x 78 mm B0.1 tray; {len(board.Solids)} STEP solids checked against floor and bosses.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("assembly",type=Path)
    args = cli.parse_args()
    export(args.output,args.assembly)
