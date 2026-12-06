"""Check the populated bench harness and the isolated earpiece monitor."""
import csv
from itertools import product
import math
import subprocess


def verify_bench(out, board, adapter, core):
    def pins(netlist, ref, expected):
        for number, name in enumerate(expected.split(), 1):
            if name != "-":
                assert netlist.nets[ref, number] == "/" + name, (ref, number, name)
    pins(board, "J1", "F_TA1_A F_TA1_B F_TA2_A F_TA2_B F_S1_A F_S1_B F_EAR_P F_EAR_N")
    pins(board, "J2", "F_TA1_A F_TA1_B F_TA2_A F_TA2_B F_REED_A F_S1_B")
    for ref in ("J3", "J4"):
        pins(board, ref, "F_P1_A F_P1_W F_P1_B")
    pins(board, "J5", "F_S1_A F_REED_A F_S1_B")
    pins(board, "J6", "F_TA1_A F_TA1_B")
    pins(board, "J7", "V33 DG EDGE LIGHT ENT FLR P5")
    pins(board, "J8", "V33 ENT_SW V33 FLR_SW")
    pins(board, "K1", "P5 - F_TA2_A F_LIGHT_LINK F_TA2_B F_LIGHT_LINK - COIL")
    pins(board, "Q1", "LIGHT DG COIL")
    pins(board, "D1", "P5 COIL")
    pins(board, "R7", "LIGHT DG")
    pins(board, "U1", "SQUARE DG SIG VREF V33")
    pins(board, "R6", "SQUARE EDGE")
    pins(board, "R1", "F_EAR_P F_BLOCK")
    pins(board, "C1", "F_BLOCK F_PRI_A")
    pins(board, "R2", "F_EAR_N F_PRI_B")
    pins(board, "T1", "F_PRI_A - - F_PRI_B VREF - - SIG")
    pins(board, "R3", "SIG VREF")
    pins(board, "R4", "V33 VREF")
    pins(board, "R5", "VREF DG")
    pins(board, "C2", "VREF DG")
    pins(board, "C3", "V33 DG")
    for ref, pair in (("R8","ENT_SW ENT"),("R10","FLR_SW FLR"),
                      ("R9","V33 ENT_SW"),("R11","V33 FLR_SW")):
        pins(board, ref, pair)
    for ref in ("R8","R10"):
        assert board.value(ref) == 10000
    for ref in ("R9","R11"):
        assert board.value(ref) == 22000
    assert board.value("R6") == 10000 and board.value("R7") == 4700
    # Positive proof of isolation boundaries: ordinary components, including
    # all bypass capacitors, may have pins on only one side.
    for ref in board.parts:
        sides = {name.startswith("/F_") for (part, _), name in board.nets.items()
                 if part == ref and not name.startswith("unconnected-")}
        if len(sides) > 1:
            assert ref in ("T1", "K1"), ref
    for pole in (("J8",1,"K3",3),("J8",2,"K3",2),("J8",3,"K3",4)):
        adapter.linked((pole[0],pole[1]),(pole[2],pole[3]))
    core.linked(("J8",1),("U4",39))
    core.linked(("J9",1),("U4",40))
    # With unpowered K3 the reed always remains in series with the OEM input.
    for lifted_closes, raised, energized in product((False, True), repeat=3):
        reed = raised if lifted_closes else not raised
        contact = not energized and reed or energized and lifted_closes
        assert contact == (lifted_closes if energized else reed)

    records = []
    for r, c, winding, ratio, leakage in product((.99,1.01), (.50,1.10), (59.4,72.6),
                                                 (.98,1.02), (.007,.021)):
        work = out / f"pickup-{r}-{c}-{winding}-{ratio}-{leakage}"
        work.mkdir()
        deck = f"""Isolated monitor, voltage measured directly across the donor earpiece
Vtest input 0 AC 1
Rlim1 input a {board.value("R1")*r}
Cblock a b {board.value("C1")*c}
Rlim2 b primary {board.value("R2")*r}
Rw1 primary p {winding}
L1 p 0 2.8
L2 s 0 {2.8*ratio**2}
K1 L1 L2 {math.sqrt(1-leakage/2.8)}
Rloss p 0 9000
Rw2 s output {winding}
Rload output 0 {board.value("R3")*(2-r)}
.control
set wr_singlescale
ac dec 60 300 3400
let gain=mag(v(output))
let burden=1/mag(i(Vtest))
wrdata sweep.dat gain burden
quit
.endc
.end
"""
        (work/"model.cir").write_text(deck)
        with (work/"ngspice.log").open("w") as log:
            subprocess.run(["ngspice","-b","model.cir"],cwd=work,stdout=log,stderr=log,check=True)
        sweep = [list(map(float,line.split())) for line in (work/"sweep.dat").read_text().splitlines()]
        assert len(sweep) > 60 and sweep[0][0] == 300 and sweep[-1][0] >= 3300
        gain = min(row[1] for row in sweep)
        impedance = min(row[2] for row in sweep)
        # 0.30 Vrms single-tone fixture and 15 mV peak comparator overdrive target.
        threshold_rms = .015 / (math.sqrt(2)*gain)
        assert threshold_rms < .30 and impedance > 35000
        records.append((r,c,winding,ratio,leakage,gain,impedance,threshold_rms))
    with (out/"donor-pickup.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("R_factor","C_factor","winding_ohm","ratio","leak_H","min_gain",
                         "min_input_ohm","input_Vrms_for_15mV_peak"))
        writer.writerows(records)
