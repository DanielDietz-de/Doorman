"""Prevent a stock pad-numbering substitution when updating from the library."""
from pathlib import Path
import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[2]

def get_board(name):
    folder = ROOT / "hardware" / name
    return pcb.LoadBoard(str(folder / f"doorman_{name}.kicad_pcb"))

def pads(footprint):
    def mm(v):
        return round(pcb.ToMM(v), 4)
    return sorted((p.GetNumber(), mm(p.GetFPRelativePosition().x), mm(p.GetFPRelativePosition().y),
                   mm(p.GetSize().x), mm(p.GetSize().y), str(p.GetLayerSet().FmtHex()))
                  for p in footprint.Pads())

def by_pin(board, ref):
    return {int(p.GetNumber()):p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber()}

audio = get_board("extension_audio")
core = get_board("core_board")
for ref in ("U2", "U3", "J4"):
    placed = audio.FindFootprintByReference(ref)
    name = str(placed.GetFPID().GetLibItemName())
    lib = pcb.FootprintLoad(str(ROOT / "hardware/extension_audio/footprints"), name)
    assert lib and pads(placed) == pads(lib), ref

# Connector contacts face each other. The extension silk uses row numbers.
# Also verify actual relative geometry independent of which nets are named GND.
top, base = by_pin(audio,"J4"), by_pin(core,"J4")
mating = (13,11,9,7,5,3,1,14,12,10,8,6,4,2)
assert len(top) == len(base) == len(mating)
for number, mapped in enumerate(mating, 1):
    a,b = top[number].GetFPRelativePosition(),base[mapped].GetFPRelativePosition()
    assert abs(a.x-b.x) < 10 and abs(a.y+b.y) < 10, (number, mapped, a, b)
expected = {1:("TX_POS","TX_POS"),2:("ENTRANCE_INPUT","VBUS"),3:("GND","GND"),
            4:("I2S_BCLK","IO17"),5:("I2S_DAT_OUT","IO15"),6:("GND","GND"),
            7:("I2C_CLK","IO13"),8:("TX_NEG","TX_NEG"),9:("GND","GND"),
            10:("I2S_MCLK","IO7"),11:("I2S_LRCK","IO18"),12:("I2S_DAT_IN","IO16"),
            13:("I2C_DAT","IO14"),14:("+3.3V","+3.3V")}
for pin,(audio_net,core_net) in expected.items():
    assert (top[pin].GetNetname(),base[mating[pin-1]].GetNetname()) == (audio_net,core_net), pin
print("Placed lands and all 14 mating contacts verified.")

adapter = get_board("handset_adapter")
for ref in ("T1", "T2", "L1"):
    placed = adapter.FindFootprintByReference(ref)
    name = str(placed.GetFPID().GetLibItemName())
    lib = pcb.FootprintLoad(str(ROOT / "hardware/handset_adapter/DoormanAdapter.pretty"), name)
    assert lib and pads(placed) == pads(lib), ref
for ref in ("T1", "T2"):
    winding = by_pin(adapter, ref)
    for pin, xy in {1:(0,0), 4:(7.62,0), 8:(0,12.70), 5:(7.62,12.70)}.items():
        pos = winding[pin].GetFPRelativePosition()
        assert (round(pcb.ToMM(pos.x),2), round(pcb.ToMM(pos.y),2)) == xy
        assert winding[pin].GetDrillSize().x == pcb.FromMM(1.05)

for name, board in (("core_board", core), ("extension_audio", audio), ("handset_adapter", adapter),
                    ("donor_bench", get_board("donor_bench"))):
    for placed in board.GetFootprints():
        if placed.IsDNP() or placed.IsExcludedFromBOM() or placed.GetAttributes() & pcb.FP_BOARD_ONLY:
            continue
        paths = [Path(m.m_Filename.replace("${KIPRJMOD}", str(ROOT / "hardware" / name))
                      .replace("${KICAD9_3DMODEL_DIR}", "/usr/share/kicad/3dmodels")) for m in placed.Models()]
        assert any(p.is_file() and (p.suffix.lower() in (".step",".stp") or
                   p.with_suffix(".step").exists()) for p in paths), (name, placed.GetReference(), paths)
print("Adapter lands, transformer top-view orientation and populated STEP models verified.")


# Use independent drawing coordinates to catch raw pad-1 output, wrong sign
# and rotations (the 2-pin connector on the adapter is rotated 90 degrees).
from decimal import Decimal
import sys
sys.path.insert(0, str(ROOT / "engineering/assembly"))
from export import off_origin_centers
bench = get_board("donor_bench")
for board, ref, expected in ((bench, "J1", ("20.750", "-6.525")), (bench, "T1", ("35.810", "-31.350"))):
    assert off_origin_centers(board)[ref] == list(map(Decimal, expected))
pos = adapter.FindFootprintByReference("J9").GetPosition()
assert off_origin_centers(adapter)["J9"] == [Decimal(pos.x+525000)/1000000, -Decimal(pos.y-1250000)/1000000]
print("THT insertion centers verified against the package drawings.")
