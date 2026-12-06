# HTS 711 engineering configuration

The reference installation is provisionally an HTS 711-01 W. The PCB revision,
existing parallel devices, handset connector, hook-switch poles and opener pad
assignment still need confirmation. The Siedle 1+n bus has proprietary states.
The door station and original HT continue to handle loop seizure and release.
The DIY boards use external regulated power and isolated transducer and contact
interfaces. Never wire terminals 1, 7 or ERT to a Doorman connector.

## Ring identification

Siedle's 2004–05 planning manual shows the NSC 602 with the HTS 711. Its product
information assigns S1/S2 to the entrance ring and S1/S3 to the floor ring.
Reserve both dry contacts for this low-voltage harness. Check the real topology
against the manufacturer's limits on parallel devices and side controllers.

Use one 10 kΩ ±1% resistor in series with each NSC output and one 22 kΩ ±1%
resistor across each individual contact at the NSC end. Drive S1 from regulated
3.3 V. S2 returns via its series resistor to audio J2.1 (entrance), S3 via its
series resistor to core J2.7 (floor). Ground stays on the electronics side.
Each board channel has 18 kΩ in series and 10 kΩ to ground at the ADC.
A cable short to the excitation rail, broken return or short to ground is a fault.
A weld inside a contact is indistinguishable from a held button. An idle period
is required before another press. Basic supervised DC wiring does not identify
crossed channels or every possible multiple fault.

| Signal | Wire/pin | Purpose |
|---|---|---|
| Regulated 3.3 V ±2% | Core J2.5 / J2.4 | Supply / return. Use an isolated, current-limited source capable of ≥0.8 A. |
| TX+ / TX− | Core J2.2 / J2.3 | Differential AC output for a transformer primary and characterized load only. |
| RX− / RX+ | Audio J3.1 / J3.2 | AC-coupled transformer secondary to the codec. Leave J3.3 isolated on the field side. |
| Entrance / floor | Audio J2.1 / core J2.7 | Supervised NSC dry-contact returns. |
| Hook request | Core J2.6 | GPIO41 heartbeat to the default-off driver. |
| Opener request | Core J2.8 / J2.9 | Isolated request from GPIO42, for the pulse limiter only. |
| Unused power pad | Core J2.1 | Leave open. USB power, buck and raw bus bridge are unpopulated. |

Use twisted pairs for the audio primaries and secondaries. No digital ground
or shield may bypass the isolation barrier to the handset. The RX harness can
be soldered through the unpopulated J3 holes and requires strain relief.
Do not place a powered external supply on the protected 1+n terminals.

## Audio and power decisions

Two modular boards preserve the independently testable ES8311 and RF core.
The Siedle population removes the raw TCS bridge, transmitters, power jumper
and USB/bus power paths. The old AP63203 is a DNP. The original buffered output
had 150 Ω and 2.2 µF in each leg. This build uses 62 Ω and 10 µF per leg and
separates RX from TX by omitting R1/R3. U3 is TI TLV9002IDSGR with a grounded
exposed pad. The ST TS972IQT has a different package and exposed-pad requirement.
Fit only the specified TI device. The ES8311 address strap pulls CE high through
10 kΩ (R12 fitted, R5 DNP). A digital right-channel DAC reference feeds AEC.

The linear AC model assumes ideal differential unity buffers with 0–10 Ω
effective output resistance per leg. It includes resistor tolerance, a 50–110%
effective capacitance range and 300/600/1200 Ω differential resistive loads.
Transformer low-frequency saturation, op-amp limits, actual handset impedance,
loop stability, common-mode range, clipping, acoustic coupling and THD require
physical characterization. Use a floating transformer per direction and switch
the handset adapter to high impedance when idle. Prototype component stock,
quantities, cable construction and enclosure fit require final inspection.

## Manufacturer references

- [Siedle 1+n handbook and NSC connection to HTS 711](https://www.siedle.de/xs_db/DOKUMENT_DB/www/Planungs_und_Installationsrichtlinien/Archiv_Planung_und_Installation/Planung_1%2Bn/Planung_Installation_1%2Bn_2004-2005_089969_DE.pdf)
- [Siedle NSC 602 installation instructions](https://www.siedle.com/xs_db/DOKUMENT_DB/www/Produktinformationen/NSC_602-0_200017874-00_PI--.pdf)
- [TI TLV9002](https://www.ti.com/lit/ds/symlink/tlv9002.pdf)
- [ST TS972](https://www.st.com/resource/en/datasheet/ts972.pdf)
- [ES8311 data sheet](https://download.kamami.pl/p1199750-ES8311.DS.pdf)
