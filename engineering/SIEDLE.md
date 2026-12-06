# HTS 711 engineering configuration

The supplied PCB photographs identify the reference indoor station as HTS 711-01. The housing suffix is unverified. The PCB revision,
existing parallel devices, handset connector, hook-switch poles and opener pad
assignment still need confirmation. The Siedle 1+n bus has proprietary states.
The door station and original HT continue to handle loop seizure and release.
The DIY boards use external regulated power and isolated transducer and contact
interfaces. Never wire terminals 1, 7 or ERT to a Doorman connector.

The optional B0.1 donor bench connects external controls and an isolated tone pickup. [Bench wiring, firmware and acceptance](BENCH.md)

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
| Regulated 3.3 V | Core J2.5 / J2.4 | Supply / return from adapter J2.1 / J2.2. The adapter is the sole supply when connected. |
| TX+ / TX− | Core J2.2 / J2.3 | Differential AC output for a transformer primary and characterized load only. |
| RX− / RX+ | Audio J3.1 / J3.2 | AC-coupled transformer secondary to the codec. Leave J3.3 isolated on the field side. |
| Entrance / floor | Audio J2.1 / core J2.7 | Supervised NSC dry-contact returns. |
| Hook request | Core J2.6 | GPIO41 heartbeat to adapter J3.1. |
| Opener request | Core J2.8 / J2.9 | PhotoMOS contact across adapter J3.3 and J3.4 (3.3 V and trigger). |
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

The TI TLV9002 Rev C buffer macromodel from archive SBOMAL2D also runs differential large-signal and noise analysis in ngspice. At 0.6 V peak per ideal DAC leg, 300/1200 Ω resistive loads, 300/1000/3400 Hz, two passive corners, 3.10/3.48 V and 40/0 °C, the 12 S0.1 cases retain at least 0.94 V modeled output-to-rail headroom. After eight input-network time constants, two consecutive four-period windows must agree to within 0.0003 percentage points in harmonic ratio. The second-through-fifth harmonic ratio is 0.013–0.018%, and the 300–3400 Hz buffer/output-network noise is 1.95–2.62 µVrms. At 1 kHz, 300 Ω and the low-rail/hot corner, the old RC population delivers 0.449 V/V and S0.1 delivers 0.699 V/V (3.83 dB more). This model excludes codec noise/distortion, transformer saturation, protection diode parasitics and the actual handset. Bench THD+N and acoustic gain are measured separately.

The simulation fetches TI's published archive by digest. An offline build can set DOORMAN_TI_MODEL to a cached copy of the exact archive. [TI TLV9002 design resources](https://www.ti.com/product/TLV9002)

## Handset adapter and harness

Connect a single external, isolated 5.0 V DC supply rated at least 1.5 A and current limited to J1.1 (+) and J1.2 (return). Qualified operating range at this connector is a prototype target of 4.75–5.25 V. Adapter U1 supplies both digital boards. USB power paths on the Siedle core remain unpopulated. Core J2.5 must never receive a second supply while the adapter is attached.

| Adapter | Connection | Function |
|---|---|---|
| J2.1 / .2 | Core J2.5 / .4 | Regulated 3.3 V and ground. |
| J2.3 / .4 | Core J7 / J5 test pads | GPIO9 remote enable and GPIO11 seated sense. Solder separate strain-relieved leads. Core R27 pulls a disconnected sense lead low. |
| J3.1 / .2 | Core J2.6 / .4 | Heartbeat and its adjacent return. |
| J3.3 / .4 | Core J2.8 / .9 | Low-voltage trigger through the isolated GPIO42 contact. |
| J4.1 / .2 | Independent normally open magnetic contact closing with the handset seated | Carries the 5 V relay-coil current. Fit a dedicated insulated magnet/reed assembly. Preserve the OEM hook contact for J8. |
| J5.1 / .2 | Core J2.2 / .3 | Differential TX to the primary of T1. |
| J5.3 / .4 | Audio J3.1 / .2 | Differential RX from T2. |
| J6.1 / .2 / .3 / .4 | Station-side microphone +/− and earpiece +/− | K1/K2 common poles. |
| J7.1 / .2 / .3 / .4 | Original handset microphone +/− and earpiece +/− | K1/K2 normally closed, maintaining the OEM path when unpowered. |
| J8.1 / .2 / .3 and .4 / .5 / .6 | Hook COM/NC/NO for two independent poles | Select the reversible harness topology from the actual measured hook truth table. A removable jumper restores the OEM path for any series contact. |
| J9.1 / .2 | Two verified opener-button pads | Two series normally-open contacts of K4. This is the original local button circuit. |
| NSC harness | S1/S2/S3 as specified above | Separate harness with 10 kΩ + 22 kΩ per channel at the NSC and insulated terminations. |

Do not assume hook or transducer pin numbering from the exterior handset model. Verify the common electrode of microphones that share a wire with the receiver. An installation with inseparable transducer returns requires a separately reviewed harness. Never join a handset return to digital ground. Terminate unused changeover leads individually. The red/white stripes and wire colours of an existing installation do not establish polarity.

U4 checks heartbeat timeout, firmware enable and physical cradle. U6/U7 condition the slow request and seat signals. U5 is held in asynchronous clear while permission is absent. Only a new request edge sets Q. U3 and Q4 limit the opener pulse and discard a prior pulse on permission loss. U2 needs rising heartbeat edges within its timing window. The firmware toggles every 100 ms. K1/K2/K3 use the common guarded coil return. The cradle contact interrupts coil power directly. Test reed switching at the maximum combined coil load including the actual cable, and verify that the original handset releases before re-arming.

The shielded 2.2 µH inductor has a catalog saturation rating of 6 A and maximum DCR of 61 mΩ. The fixed 3.3 V TPS62162 targets up to 0.8 A on this design, including radio peaks. At 5.25 V, 3.3 V output, 0.8 A and 1.76 µH, the nominal-frequency 2.25 MHz ripple calculation gives 0.31 A peak-to-peak and 0.96 A peak. With 80% assumed system efficiency, total converter loss is 0.66 W. Applying the reference WSON junction-to-ambient figure 61.8 K/W to all of that loss gives about 81 °C at 40 °C ambient. This reference-board estimate requires thermal and ripple measurements on this layout. Compare 3.3 V startup with adapter only and the complete stack (roughly 20 and 85 µF nominal bulk capacitance). Check the shielded switch node, radio TX bursts, regulator PFM tones and receiver noise in the closed case.

T1/T2 are Bourns LM-NP-1001-B1L. The manufacturer's REV 05/11 bottom view gives 1–4 and 8–5 winding pairs. The board top view has 7.62 mm winding span and 12.70 mm between rows. The STEP is the lead/body envelope built from that drawing. C6/C7 isolate the field-side DC operating point, and R18/R19 are omitted until the OEM bias/load is measured. The linear model includes winding resistance, inductance, leakage and nominal shunt loss. Site impedance and the field-side attenuation are bench qualification items.

## Antenna and enclosure

The nearest audio-ground via at x 101.240, y 48.412 mm on the audio PCB lies 1.646 mm from the projected edge of the module antenna region in the nominal assembly. A nominal 6.3 mm board separation falls short of Espressif’s 15 mm end-product recommendation. The modular stack therefore requires a radio comparison against the bare core at the same location. See the numerical limits in ABNAHME.md. Radio results have not been measured. A failed comparison requires a changed stack or antenna design before field use.

[Espressif ESP32-S3 hardware design guidelines, module placement](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)

## Manufacturer references

- [Siedle 1+n handbook and NSC connection to HTS 711](https://www.siedle.de/xs_db/DOKUMENT_DB/www/Planungs_und_Installationsrichtlinien/Archiv_Planung_und_Installation/Planung_1%2Bn/Planung_Installation_1%2Bn_2004-2005_089969_DE.pdf)
- [Siedle NSC 602 installation instructions](https://www.siedle.com/xs_db/DOKUMENT_DB/www/Produktinformationen/NSC_602-0_200017874-00_PI--.pdf)
- [TI TLV9002](https://www.ti.com/lit/ds/symlink/tlv9002.pdf)
- [ST TS972](https://www.st.com/resource/en/datasheet/ts972.pdf)
- [ES8311 data sheet](https://download.kamami.pl/p1199750-ES8311.DS.pdf)

- [Bourns LM-NP-1001-B1L](https://www.bourns.com/docs/product-datasheets/lmnplp.pdf)
- [Bourns SRP4020TA](https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf)
- [TI TPS62162](https://www.ti.com/lit/ds/symlink/tps62162.pdf)
- [TI clocked interlock](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf)
- [TI Schmitt input buffer](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf)
- [ADI LTC6993](https://www.analog.com/en/products/ltc6993-1.html)
- [Omron G6K](https://components.omron.com/us-en/products/relays/G6K)
The fixed converter's DC accuracy includes up to −3.5/+4% in power-save mode (TI table 7.5). The controller and supervised-input corner tests use 3.10–3.48 V at the module, adding margin for harness loss and transients beyond the reference DC range. The 3.3 V rail and the cradle divider must be verified simultaneously under wireless load.
