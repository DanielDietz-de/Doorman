"""Mechanical envelope for Bourns LM-NP-1001-B1L, REV 05/11, dimensions in mm."""
from pathlib import Path
import sys
import FreeCAD as App
import Part

v = App.Vector
doc = App.newDocument("Transformer")
# FreeCAD +Y points up in a KiCad footprint viewed from above.
body = Part.makeBox(17.70, 17.70, 10.50, v(-5.04, -15.20, 0))
for x in (0, 7.62):
    for y in (0, -12.70):
        body = body.fuse(Part.makeCylinder(0.30, 3.2, v(x, y, -3.2)))
model = doc.addObject("Part::Feature", "LM_NP_1001_B1L")
model.Shape = body.removeSplitter()
assert model.Shape.isValid()
doc.recompute()
Part.export([model], str(Path(sys.argv[1]).resolve()))
