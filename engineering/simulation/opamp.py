"""Loaded large-signal and noise tests of the two TX followers with TI's pinned model."""
import cmath
import csv
import hashlib
from io import BytesIO
from itertools import product
import math
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

TI_URL = "https://www.ti.com/lit/zip/sbomal2d"
ZIP_HASH = "516e3f6405b699003d94840520966d7599c6c3af37f37c69541f9ed7ae211fe6"
MODEL_HASH = "8d482d075395aa6d995354f6289f819120ba66126c88c23fb1113b8c14a81b18"


def model():
    cache = os.getenv("DOORMAN_TI_MODEL")
    if cache:
        payload = Path(cache).read_bytes()
    else:
        with urlopen(TI_URL, timeout=60) as response:
            payload = response.read()
    if hashlib.sha256(payload).hexdigest() != ZIP_HASH:
        raise ValueError("TI model archive differs from reviewed revision")
    with ZipFile(BytesIO(payload)) as archive:
        library = archive.read("tlv9002.lib")
    if hashlib.sha256(library).hexdigest() != MODEL_HASH:
        raise ValueError("unexpected TLV9002 subcircuit")
    return library


def harmonics(interval):
    y = [row[1] for row in interval]
    peaks = [2/len(y)*abs(sum(v*cmath.exp(-2j*math.pi*k*i/256) for i,v in enumerate(y)))
             for k in range(1,6)]
    return peaks[0] / 1.2, 100*math.sqrt(sum(v*v for v in peaks[1:])) / peaks[0]


def run_cases(output, circuit):
    series_nominal, output_cap, input_cap, bias = (circuit.value(ref) for ref in ("R6","C12","C8","R8"))
    for ref,expected in (("R10",series_nominal),("C4",output_cap),("C14",input_cap),
                         ("R7",bias),("R4",bias),("R9",bias)):
        assert math.isclose(circuit.value(ref), expected), f"{ref}: asymmetric TX network"
    rows = []
    library = model()
    # Six load/frequency combinations at two rail, ambient and passive corners.
    # The additional upstream population is compared at exactly the same conditions.
    cases = list(product((300,1200), (300,1000,3400), (0,1)))
    with TemporaryDirectory() as working:
        tmp = Path(working)
        (tmp/"tlv9002.lib").write_bytes(library)
        (tmp/".spiceinit").write_text("set ngbehavior=ps\n")
        for idx,(load,frequency,corner) in enumerate(cases + [(300,1000,0)]):
            base = idx == len(cases)
            rail, temp, rscale, cscale = ((3.10,40,1.01,0.5),(3.48,0,0.99,1.10))[corner]
            series = (150 if base else series_nominal) * rscale
            coupling = (2.2e-6 if base else output_cap) * cscale
            dt = 1/(frequency*256)
            # Each input sees a 10k/10k divider. Discard eight input RC time
            # constants before the final 12 periods, then check convergence.
            settle_cycles = math.ceil(8 * bias/2 * input_cap * cscale * frequency)
            start, stop = settle_cycles/frequency, (settle_cycles+12)/frequency
            deck = f"""Doorman loaded TX, 0.6 V peak per DAC output, symmetric drive
.include tlv9002.lib
.temp {temp}
Vcc rail 0 {rail}
Vtone a 0 dc 0 sin(0 0.6 {frequency}) ac 1
Ein b 0 a 0 -1
CinA a inA {input_cap*cscale}
CinB b inB {input_cap*cscale}
R1 rail inA {bias}
R2 inA 0 {bias}
R3 rail inB {bias}
R4 inB 0 {bias}
Xpos inA p rail 0 p TLV9002
Xneg inB n rail 0 n TLV9002
Rp p cp {series}
Rn n cn {series}
Cp cp op {coupling}
Cn cn on {coupling}
Rload op on {load}
Rref on 0 100meg
.control
set wr_singlescale
tran {dt} {stop} {start} {dt}
linearize v(op) v(on) v(p) v(n)
let diff = v(op)-v(on)
wrdata transient.dat diff v(p) v(n)
noise v(op,on) Vtone dec 40 300 3400
print onoise_total
quit
.endc
.end
"""
            folder = output / f"tlv9002-{idx:02d}"
            folder.mkdir()
            (folder/"model.cir").write_text(deck)
            (tmp/"model.cir").write_text(deck)
            trace = tmp/"transient.dat"
            trace.unlink(missing_ok=True)
            result = subprocess.run(["ngspice","-b","model.cir"],cwd=tmp,capture_output=True,text=True,check=True)
            log = result.stdout + result.stderr
            match = re.search(r"onoise_total\s*=\s*([0-9.eE+-]+)", log)
            if match is None:
                raise ValueError("missing integrated noise for " + folder.name)
            rms_noise = float(match[1])
            data = [list(map(float,line.split())) for line in trace.read_text().splitlines()]
            # Four whole periods sampled uniformly, excluding t_stop itself.
            interval = data[8*256:12*256]
            assert len(interval) == 1024 and abs(interval[-1][0]-interval[0][0]-1023*dt) < dt/100
            assert abs(interval[0][0]-(settle_cycles+8)/frequency) < dt/100
            gain, thd = harmonics(interval)
            prior_gain, prior_thd = harmonics(data[4*256:8*256])
            assert abs(gain-prior_gain) < 0.00015 and abs(thd-prior_thd) < 0.0003
            headroom = min(min(r[2],r[3],rail-r[2],rail-r[3]) for r in interval)
            assert all(math.isfinite(x) for x in (gain,thd,headroom,rms_noise))
            assert 0.40 < gain < 1 and thd < 1 and headroom > 0.60 and 0 < rms_noise < 20e-6
            rows.append(("2.3.0 RC reference" if base else "S0.1",load,frequency,rail,temp,
                         gain,thd,headroom,1e6*rms_noise))
    reference = rows[-1]
    new = next(row for row in rows if row[0]=="S0.1" and row[1:5]==reference[1:5])
    assert 20*math.log10(new[5]/reference[5]) > 2
    with (output/"tlv9002-transient.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("population","load_ohm","frequency_hz","supply_v","temp_c","gain_V_per_V",
                         "harmonics_2_to_5_percent","min_rail_headroom_V","output_noise_uVrms_300_3400"))
        writer.writerows(rows)
