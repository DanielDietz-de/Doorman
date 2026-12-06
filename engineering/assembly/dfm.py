"""Check the nominal copper and drilling envelope for the selected 1 oz FR-4 process."""
import argparse
import json
from pathlib import Path
import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[2]


def check(name, layers):
    project = ROOT / "hardware" / name / ("doorman_" + name)
    board = pcb.LoadBoard(str(project.with_suffix(".kicad_pcb")))
    rules = json.loads(project.with_suffix(".kicad_pro").read_text())["board"]["design_settings"]["rules"]
    assert board.GetCopperLayerCount() == layers
    assert rules["min_clearance"] >= 0.10
    assert rules["min_copper_edge_clearance"] >= 0.30
    tracks, via_holes, via_rings, pth_rings = [], [], [], []
    for track in board.GetTracks():
        if isinstance(track, pcb.PCB_VIA):
            drill = track.GetDrillValue()
            via_holes.append(pcb.ToMM(drill))
            for layer in (pcb.F_Cu, pcb.B_Cu):
                via_rings.append(pcb.ToMM(track.GetWidth(layer) - drill) / 2)
        else:
            tracks.append(pcb.ToMM(track.GetWidth()))
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetAttribute() != pcb.PAD_ATTRIB_PTH:
                continue
            copper, drill = pad.GetSize(), pad.GetDrillSize()
            pth_rings.append(pcb.ToMM(min(copper.x-drill.x, copper.y-drill.y)) / 2)
    result = {"copper_layers": layers, "min_track_mm": min(tracks), "min_via_drill_mm": min(via_holes),
              "min_via_ring_mm": min(via_rings), "min_pth_ring_mm": min(pth_rings),
              "drc_min_clearance_mm": rules["min_clearance"],
              "drc_min_copper_edge_mm": rules["min_copper_edge_clearance"]}
    assert result["min_track_mm"] >= 0.10
    assert result["min_via_drill_mm"] >= 0.20 and result["min_via_ring_mm"] >= 0.10
    assert result["min_pth_ring_mm"] >= (0.18 if layers == 2 else 0.15)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    path = cli.parse_args().output
    values = {n: check(n, layers) for n, layers in (("core_board",4),("extension_audio",4),("handset_adapter",2),("donor_bench",2))}
    path.write_text(json.dumps(values, indent=2) + "\n")
