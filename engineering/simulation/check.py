"""Verify the assembled voice and supervised-contact networks against KiCad netlists."""
from adapter import verify_adapter
from opamp import run_cases
from donor_bench import verify_bench

import argparse
import csv
from itertools import product
import math
import re
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]

class Netlist:
    def __init__(self, board, out):
        xml = out / (board + ".xml")
        sch = ROOT / "hardware" / board / ("doorman_" + board + ".kicad_sch")
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", xml, sch], check=True)
        doc = ET.parse(xml)
        self.parts = {p.get("ref"): p for p in doc.findall(".//components/comp")}
        self.nets = {(p.get("ref"), int(p.get("pin"))): n.get("name")
                     for n in doc.findall(".//nets/net") for p in n.findall("node")
                     if p.get("pin").isdigit()}

    def value(self, ref):
        part = self.parts[ref]
        assert part.find("property[@name='dnp']") is None, ref
        value = part.findtext("value")
        embedded = re.fullmatch(r"(\d+)([KR])(\d+)", value)
        if embedded:
            whole, unit, decimal = embedded.groups()
            return float(whole + "." + decimal) * (1000 if unit == "K" else 1)
        for suffix, scale in (("uF", 1e-6), ("K", 1000), ("R", 1)):
            if value.endswith(suffix):
                return float(value.removesuffix(suffix)) * scale
        raise ValueError(f"{ref} has unsupported value {value}")

    def linked(self, *pins):
        assert len({self.nets[p] for p in pins}) == 1, pins

    def omitted(self, refs):
        for ref in refs.split():
            assert self.parts[ref].find("property[@name='dnp']") is not None, ref

def audio(out, a):
    a.omitted("R1 R3 R5 C3 C5")
    for p in [(("U3",1),("U3",2),("R10",2)), (("R10",1),("C4",2)),
              (("C4",1),("J4",8)), (("U3",7),("U3",6),("R6",1)),
              (("R6",2),("C12",2)), (("C12",1),("J4",1)),
              (("J3",1),("C7",2)), (("C7",1),("U2",17)),
              (("J3",2),("C6",2)), (("C6",1),("U2",18)),
              (("R12",1),("U2",20)), (("R12",2),("U2",11))]:
        a.linked(*p)
    assert a.nets["R12",2] == "+3.3V"
    r1,r2 = a.value("R6"),a.value("R10")
    c1,c2 = a.value("C4"),a.value("C12")
    # Transfer from differential buffer outputs to a resistive transformer test load.
    # Margin for MLCC bias + tolerance + temperature: 50% minimum effective C.
    # Effective per-leg source output resistance 0..10 ohms is a model assumption.
    rows=[]
    for load,scale_r,scale_c,rs in product((300,600,1200),(.99,1.01),(.50,1.10),(0,10)):
        a1,a2=r1*scale_r+rs,r2*scale_r+rs
        b1,b2=c1*scale_c,c2*scale_c
        work=out/f"ac-{load}-{scale_r}-{scale_c}-{rs}"
        work.mkdir()
        deck=f"""Balanced audio filter, .5 V AC per buffer, opposite phase
Vp p 0 ac 0.5
Vn n 0 ac 0.5 180
Rplus p c1 {a1}
Cplus c1 outp {b1}
Rminus n c2 {a2}
Cminus c2 outn {b2}
Rload outp outn {load}
Rref outn 0 1G
.control
set wr_singlescale
ac dec 40 300 3400
let gain = mag(v(outp)-v(outn))
wrdata sweep.dat gain
quit
.endc
.end
"""
        (work/"model.cir").write_text(deck)
        with (work/"ngspice.log").open("w") as log:
            subprocess.run(["ngspice","-b","model.cir"],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
        sweep=[tuple(map(float,line.split())) for line in (work/"sweep.dat").read_text().splitlines()]
        assert len(sweep)>=40
        for freq,gain in sweep:
            xc=(1/b1+1/b2)/(2*math.pi*freq)
            analytic=load/math.hypot(load+a1+a2,xc)
            assert abs(gain-analytic)<1e-5, (freq,gain,analytic)
        assert min(row[1] for row in sweep) >= {300:.59,600:.76,1200:.87}[load]
        rows.append((load,scale_r,scale_c,rs,sweep[0][1],sweep[-1][1]))
    with (out/"audio-corners.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("load_ohm","R_factor","C_factor","driver_ohm_per_leg","gain_300Hz","gain_last"))
        writer.writerows(rows)

def contacts(out, core):
    core.omitted("D1 D2 D5 D6 D7 U2 L1 JP1 D8 R5 R13 R15 R18")
    for cap,res in (("C9","R16"),("C10","R20")):
        core.linked((cap,1),(res,1))
        core.linked((cap,2),(res,2))
    core.linked(("J2",6),("U4",37))
    core.linked(("J2",7),("R19",1))
    core.linked(("R19",2),("U4",8),("R20",1))
    core.linked(("J4",11),("R17",1))
    core.linked(("R17",2),("U4",14),("R16",1))
    core.linked(("J2",2),("J4",13))
    core.linked(("J2",3),("J4",14))
    rows=[]
    for channel,series,shunt in (("entrance","R17","R16"),("floor","R19","R20")):
        for mode,window in (("idle",(.44,.67)),("active",(.74,1.00)),("short_rail",(1.00,1.40))):
            readings=[]
            for supply,x,y,z,w,adc_error in product((3.10,3.48),(.99,1.01),(.99,1.01),
                                                    (.99,1.01),(.99,1.01),(-.04,.04)):
                pull=core.value(shunt)*x
                remote=0 if mode=="short_rail" else 10000*z+(22000*w if mode=="idle" else 0)
                readings.append(supply*pull/(pull+core.value(series)*y+remote)+adc_error)
            assert min(readings)>window[0] and max(readings)<window[1],(channel,mode,min(readings),max(readings))
            rows.append((channel,mode,min(readings),max(readings)))
    with (out/"supervision.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("channel","condition","min_V","max_V"))
        writer.writerows(rows)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    out=cli.parse_args().output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    core = Netlist("core_board",out)
    contacts(out, core)
    adapter = Netlist("handset_adapter",out)
    verify_adapter(out, adapter, core)
    verify_bench(out, Netlist("donor_bench",out), adapter, core)
    audio_board = Netlist("extension_audio",out)
    audio(out, audio_board)
    run_cases(out, audio_board)
    print("Supervision, interlocks, 32 donor pickup sweeps, 24 filter sweeps, 16 transformer sweeps and 13 TI macromodel cases passed.")
