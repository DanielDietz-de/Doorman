"""Export engineering assembly files from matching KiCad schematic and board."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
import hashlib
import pcbnew
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
BOARDS = {"core_board": ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"),
          "extension_audio": ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"),
          "handset_adapter": ("F.Cu", "B.Cu"), "donor_bench": ("F.Cu", "B.Cu")}
SURFACE = ("F.Paste", "B.Paste", "F.SilkS", "B.SilkS", "F.Mask", "B.Mask", "Edge.Cuts")


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, header, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def run(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True)


def unique(rows, key):
    by_key = {row[key]: row for row in rows}
    if len(by_key) != len(rows):
        raise ValueError(f"duplicate {key}")
    return by_key


def off_origin_centers(board):
    """JST XH and Bourns THT footprints use pad 1 as the insertion origin."""
    centers = {}
    for footprint in board.GetFootprints():
        name = footprint.GetFPIDAsString()
        if not (name.startswith("Connector_JST:JST_XH_B") or name == "DoormanAdapter:LM-NP-1001-B1L"):
            continue
        fab = pcbnew.B_Fab if footprint.IsFlipped() else pcbnew.F_Fab
        outlines = [item.GetBoundingBox() for item in footprint.GraphicalItems()
                    if isinstance(item, pcbnew.PCB_SHAPE) and item.GetLayer() == fab]
        if not outlines:
            raise ValueError(f"{name}: missing fabrication body outline")
        # Work in board coordinates. Footprint rotation and bottom-side flip
        # are already applied. KiCad's absolute position CSV uses Y upwards.
        cx = (min(box.GetLeft() for box in outlines) + max(box.GetRight() for box in outlines)) // 2
        cy = (min(box.GetTop() for box in outlines) + max(box.GetBottom() for box in outlines)) // 2
        centers[footprint.GetReference()] = [Decimal(cx) / 1000000, -Decimal(cy) / 1000000]
    return centers


def assembly_tables(sch, pcb, destination, catalog, tmp):
    run("sch", "export", "bom", "--exclude-dnp", "--fields",
        "Reference,Value,Footprint,MPN,Part,LCSC,LCSC Part", "-o", tmp/"bom.csv", sch)
    run("pcb", "export", "pos", "--exclude-dnp", "--units", "mm", "--format", "csv",
        "--side", "both", "-o", tmp/"pos.csv", pcb)
    bom = unique(read_csv(tmp/"bom.csv"), "Reference")
    positions = unique(read_csv(tmp/"pos.csv"), "Ref")
    if bom.keys() != positions.keys():
        raise ValueError(f"BOM/CPL reference mismatch: {sorted(bom.keys() ^ positions.keys())}")
    centers = off_origin_centers(pcbnew.LoadBoard(str(pcb.resolve())))
    groups = defaultdict(list)
    placement = []
    for ref, row in bom.items():
        code = (row["LCSC"] or row["LCSC Part"]).strip()
        item = catalog[code]
        mpn = (row["MPN"] or row["Part"]).strip()
        pos = positions[ref]
        if mpn != item["MPN"] or pos["Package"] != row["Footprint"].split(":")[-1]:
            raise ValueError(f"{ref}: verify MPN and land pattern for {code}")
        side = {"top": "Top", "bottom": "Bottom"}[pos["Side"]]
        values = [Decimal(pos[k]) for k in ("PosX", "PosY", "Rot")]
        if ref in centers:
            values[:2] = centers[ref]
        if not all(v.is_finite() for v in values):
            raise ValueError(f"{ref}: invalid placement")
        groups[(row["Value"], pos["Package"], item["Manufacturer"], mpn, code)].append(ref)
        placement.append([ref, values[0], values[1], side, values[2]])
    write_csv(destination/"BOM.csv", ["Comment","Designator","Footprint","Manufacturer","MPN","LCSC Part #"],
              ([value, ",".join(refs), fp, maker, mpn, code]
               for (value, fp, maker, mpn, code), refs in sorted(groups.items())))
    write_csv(destination/"CPL.csv", ["Designator","Mid X","Mid Y","Layer","Rotation"], placement)


def make_zip(folder, target):
    with ZipFile(target, "x") as archive:
        for path in sorted(folder.iterdir()):
            if path.is_file():
                info = ZipInfo(path.name)
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)


def export(board_name, output, catalog):
    board_dir = ROOT/"hardware"/board_name
    project = board_dir/f"doorman_{board_name}"
    sch, pcb = project.with_suffix(".kicad_sch"), project.with_suffix(".kicad_pcb")
    destination = output/board_name
    destination.mkdir()
    with tempfile.TemporaryDirectory() as working:
        tmp = Path(working)
        assembly_tables(sch, pcb, destination, catalog, tmp)
        gerber = tmp/"gerber"
        gerber.mkdir()
        layers = BOARDS[board_name] + SURFACE
        run("pcb","export","gerbers","--layers",",".join(layers),"--no-protel-ext","-o",gerber,pcb)
        run("pcb","export","drill","--format","excellon","--excellon-separate-th",
            "--drill-origin","absolute","-o",gerber,pcb)
        names = {path.name for path in gerber.iterdir()}
        expected = {f"{project.name}-{name.replace('.', '_').replace('SilkS', 'Silkscreen')}.gbr"
                    for name in layers}
        expected.update(f"{project.name}-{suffix}" for suffix in ("PTH.drl", "NPTH.drl", "job.gbrjob"))
        if names != expected:
            raise ValueError(f"{board_name}: Gerber/drill set differs: {sorted(names ^ expected)}")
        make_zip(gerber, destination/"Gerber-Excellon.zip")
    for side, layer in (("top","F.Fab"), ("bottom","B.Fab")):
        mirror = ["--mirror"] if side == "bottom" else []
        run("pcb","export","pdf","--mode-single","--layers",layer+",Edge.Cuts",
            "--crossout-DNP-footprints-on-fab-layers",*mirror,"-o",destination/f"assembly-{side}.pdf",pcb)
    run("pcb","export","dxf","--mode-single","--layers","Edge.Cuts","-o",destination/"outline.dxf",pcb)
    run("sch","export","pdf","-o",destination/"schematic.pdf",sch)
    run("pcb","export","step","--subst-models","--no-dnp","-o",destination/"assembly.step",pcb)
    checks = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(destination.iterdir())]
    (destination/"SHA256SUMS").write_text("".join(checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the engineering board exports")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    subprocess.run(["bash", ROOT/"engineering/check-hardware.sh", (args.output/"reports").resolve()], check=True)
    subprocess.run(["/usr/bin/python3", ROOT/"engineering/assembly/dfm.py", args.output/"reports/dfm.json"], check=True)
    catalog = unique(read_csv(ROOT/"engineering/sourcing/jlcpcb-2026-12-06.csv"), "LCSC")
    for board_name in BOARDS:
        export(board_name, args.output, catalog)

