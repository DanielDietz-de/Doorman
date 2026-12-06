# Siedle 1+n engineering branch

The engineering variant uses the original Siedle station for its bus protocol. The dedicated Siedle firmware and population differ from the upstream TCS configuration. The candidate handset is an unconfirmed HTS 711-01 W.

| File | Use |
|---|---|
| [Electrical interface](SIEDLE.md) | Harness pins, call supervision, audio assumptions and data sheets |
| [Firmware](../firmware/siedle-1n/README.md) | Local installation, security, build and HA commissioning |
| [Physical acceptance](ABNAHME.md) | OEM reference, electrical, acoustic, mechanical and mobile acceptance limits |
| [Assembly export](assembly/export.py) | Strict schematic/board checks followed by BOM, CPL, Gerber, Excellon, drawings and STEP |
| [Sourcing snapshot](sourcing/jlcpcb-2026-12-06.csv) | Manufacturer, MPN, order codes, observed stock and unit price |
| [Enclosure source](../mechanical/handset-adapter/enclosure.py) | FreeCAD base and lid for all three populated PCBs (164 × 94 × 39.4 mm) |

Run from the checkout with a new output directory for each command. The EDA validation uses KiCad 9.0.2 with matching official libraries, ngspice 44.2 and Python 3. Use FreeCAD 1.0 and ESPHome 2026.11.2 for their respective exports.

```sh
python3 engineering/assembly/export.py /absolute/path/to/assembly
python3 engineering/simulation/check.py /absolute/path/to/simulation
/usr/bin/python3 engineering/tests/land_patterns.py
PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 mechanical/handset-adapter/enclosure.py /absolute/path/to/case --assembly /absolute/path/to/assembly
bash engineering/check-voice.sh /absolute/path/to/voice
```

The candidate workflow builds separate board, enclosure, firmware, Home Assistant and verification ZIPs. See [prototype publication and physical acceptance](qualification/README.md), [qualification scope](qualification/RESULTS.md), [manufacturing instructions](assembly/FERTIGUNG.md) and [cost and availability](assembly/COSTING.md). The engineering exports are for bench review. The original Core 2.2.1 / Audio 2.3.0 and upstream deployment profiles remain available on the preserved reference branches.
