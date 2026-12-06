"""Handset-adapter netlist contracts, component corners and transformer AC models."""
import csv
from itertools import product
import math
import subprocess


def verify_adapter(out, adapter, core):
    net = adapter.nets
    def pins(ref, mapping):
        for number, name in mapping.items():
            assert net[ref, number] == "/" + name, (ref, number, name, net[ref, number])
    pins("U1", {1:"DG",2:"P5",3:"P5",4:"DG",5:"DG",6:"V33",7:"SW",9:"DG"})
    pins("L1", {1:"SW",2:"V33"})
    for ref, clock, output in (("U2","HB","EN_WD"),("U3","ARMED","EN_DOOR")):
        pins(ref,{1:clock,2:"DG",5:"V33",6:output})
    pins("U4",{1:"EN_WD",2:"DG",3:"ENABLE",4:"PERMIT",5:"V33",6:"CRADLE_OK"})
    pins("U5",{1:"CLK",2:"V33",4:"DG",5:"ARMED",6:"PERMIT",7:"V33",8:"V33"})
    for ref,raw,logic in (("U6","TRIGGER","CLK"),("U7","SEATED","CRADLE_OK")):
        pins(ref,{2:raw,3:"DG",4:logic,5:"V33"})
    for ref,gate,source,drain in (("Q1","EN_WD","ENABLE_SINK","HOOK_SINK"),
                                  ("Q2","EN_DOOR","AUTH_SINK","DOOR_SINK"),
                                  ("Q3","ENABLE","DG","ENABLE_SINK"),
                                  ("Q4","ARMED","HOOK_SINK","AUTH_SINK")):
        pins(ref,{1:gate,2:source,3:drain})
    for ref,transducer,pair in (("K1","MIC","MF"),("K2","EAR","RF")):
        pins(ref,{1:"COILP",2:f"H_{transducer}_P",3:f"B_{transducer}_P",
                  4:pair+"_REMOTE",5:pair+"_REF",6:f"B_{transducer}_N",
                  7:f"H_{transducer}_N",8:"HOOK_SINK"})
    pins("K4",{1:"COILP",3:"OPEN_A",4:"OPEN_LINK",5:"OPEN_B",6:"OPEN_LINK",8:"DOOR_SINK"})
    pins("T1",{1:"TXP",4:"TXN",8:"MF_SEC",5:"MF_REF"})
    pins("T2",{1:"RXP",4:"RXN",8:"RF_SEC",5:"RF_REF"})
    pins("J4",{1:"P5",2:"COILP"})
    pins("R1",{1:"COILP",2:"SEATED"})
    pins("R2",{1:"SEATED",2:"DG"})
    core.linked(("R27",1),("U4",15),("J5",1))
    core.linked(("J7",1),("U4",13))
    assert core.nets["R27",2] == "GND"
    readings=[]
    for supply,a,b,c in product((4.75,5.25),(.99,1.01),(.99,1.01),(.99,1.01)):
        lower=1/(1/(adapter.value("R2")*b)+1/(core.value("R27")*c))
        readings.append(supply*lower/(lower+adapter.value("R1")*a))
    assert min(readings) > .75*3.366 and max(readings) < 3.234
    times=[]
    for set_ref,upper_ref,lower_ref in (("R5","R6","R7"),("R10","R11","R12")):
        for a,b in product((.99,1.01),repeat=2):
            div=adapter.value(lower_ref)*a/(adapter.value(lower_ref)*a+adapter.value(upper_ref)*b)
            assert 5.5/16 < div < 6.5/16
        nominal=262144*adapter.value(set_ref)/50000/1000  # milliseconds
        # LTC6993 long-pulse bound 2.3%; allow 4% for the IC plus the SET resistor tolerance.
        times.extend(nominal*r*osc for r,osc in product((.99,1.01),(.96,1.04)))
    assert min(times)>270 and max(times)<335
    (out/"adapter-corners.csv").write_text(
        "scenario,min,max,unit\nhandset_seated,"+f"{min(readings):.4f},{max(readings):.4f},V\n"
        +f"one_shot,{min(times):.3f},{max(times):.3f},ms\n")
    release_trace_tests()
    transformer(out, adapter)


def release_trace_tests():
    # Edge-triggered D-FF async clear, rising-edge non-retriggerable one-shot,
    # and series coil enables as checked against the exported pin assignments.
    def simulate(events):
        previous_clk=armed=False
        deadline=-1
        result=[]
        for t,seat,enable,watchdog,request in events:
            permitted=seat and enable and watchdog
            if not permitted:
                armed=False
            elif request and not previous_clk and not armed:
                armed=True
                if t >= deadline:
                    deadline=t+309
            result.append(bool(permitted and armed and t < deadline))
            previous_clk=request
        return result
    for missing in range(3):
        disabled=[True,True,True]
        disabled[missing]=False
        states=[(0,*disabled,False),(1,*disabled,True),(100,True,True,True,True),
                (101,True,True,True,False),(102,True,True,True,True),
                (130,*disabled,True),(140,True,True,True,True),(500,True,True,True,True)]
        assert simulate(states)==[False,False,False,False,True,False,False,False]
    assert simulate([(0,1,1,1,False),(10,1,1,1,True),(30,1,1,1,False),
                     (40,1,1,1,True),(319,1,1,1,True),(500,1,1,1,False),
                     (510,1,1,1,True)])==[False,True,True,True,False,False,False]


def transformer(out, board):
    # Bourns REV 05/11: 2.8 H min, 66 ohms ±10% per winding, 1:1 ±2%,
    # leakage 14 mH typical, shunt loss 9 kohm typical. Leakage and site load
    # sweeps are engineering assumptions. Models are small signal and linear.
    board.omitted("R18 R19")
    for ref,name in (("R15","100R"),("R16","470R"),("R17","470R"),("R20","470R"),("R14","4K7")):
        assert board.parts[ref].findtext("value")==name
    rows=[]
    for channel,tolerance,load,leakage in product(("tx","rx"),(-1,1),(300,1200),(.007,.021)):
        name=f"{channel}-{tolerance}-{load}-{leakage:g}"
        work=out/("transformer-"+name)
        work.mkdir()
        winding=66*(1+tolerance*.1)
        ratio=1+tolerance*.02
        mag=2.8
        k=math.sqrt(1-leakage/mag)
        cfield=board.value("C6" if channel=="tx" else "C7")*(.5 if tolerance<0 else 1.1)
        if channel=="tx":
            source=f"Rdriver src d 144\nCdriver d primary {cfield/2}\n"
            output=f"Rterm secondary 0 470\nRpad secondary a 4700\nRshunt a 0 100\nCblock a out {cfield}\nRhandset out 0 {load}"
        else:
            source=f"Rhandset src d {load}\nCblock d a {cfield}\nRlimit a primary 470\n"
            output="Rterm secondary 0 470\nCcodec secondary out 1u\nRcodec out 0 20000"
        deck=f"""Handset {name}, AC unit test input
Vtest src 0 AC 1
{source}Rw1 primary p {winding}
L1 p 0 {mag}
L2 s 0 {mag*ratio*ratio}
K1 L1 L2 {k}
Rw2 s secondary {winding}
Rloss p 0 9000
{output}
.control
set wr_singlescale
ac dec 60 300 3400
let gain=mag(v(out))
wrdata sweep.dat gain
quit
.endc
.end
"""
        (work/"model.cir").write_text(deck)
        with (work/"ngspice.log").open("w") as log:
            subprocess.run(["ngspice","-b","model.cir"],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
        data=[tuple(map(float,line.split())) for line in (work/"sweep.dat").read_text().splitlines()]
        gains=[g for _,g in data]
        assert len(gains)>60 and all(math.isfinite(g) for g in gains)
        low,high=(.005,.025) if channel=="tx" else (.10,.49)
        assert low < min(gains) <= max(gains) < high,(name,min(gains),max(gains))
        assert 20*math.log10(max(gains)/min(gains))<6
        rows.append((channel,tolerance,load,leakage,min(gains),max(gains)))
    with (out/"transformer-corners.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("channel","tolerance_sign","assumed_site_ohm","assumed_leakage_H","min_gain","max_gain"))
        writer.writerows(rows)
