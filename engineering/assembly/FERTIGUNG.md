# PCBA-Fertigung und Montage, S0.1

S0.1 umfasst drei Platinendesigns. Für den Prüfstand mit externen Bedienelementen kommt B0.1 als vierter, separater Auftrag hinzu. Die Laborwanne, Firmware und die Belegung liegen im Archiv donor_bench. Alle Platinendesigns einzeln hochladen. Auf JLCPCB pro Design zuerst **Gerber-Excellon.zip**, dann **BOM.csv** und **CPL.csv** wählen. BOM und CPL verwenden dieselben bestückten Referenzen. Die Spalte Layer enthält Top/Bottom. Die Unterseitenzeichnung ist gespiegelt. Die Positionen im F.Fab-/B.Fab-PDF und Pin-1-Markierungen gegen die Bestückungsvorschau prüfen. Kein Auftrag ist durch die Bereitstellung dieser Dateien ausgelöst.

| Parameter | Core S0.1 | Audio S0.1 | Höreradapter S0.1 |
|---|---|---|---|
| Konturmaß | 37,19 × 37,19 mm | ca. 31,83 × 30,30 mm | 88,00 × 70,00 mm |
| Kupferlagen | F.Cu / In1.Cu / In2.Cu / B.Cu | F.Cu / In1.Cu / In2.Cu / B.Cu | F.Cu / B.Cu |
| Bestückung | oben und unten | oben | oben, einschließlich THT |
| Stärke | 1,6 mm | 1,6 mm | 1,6 mm |

FR-4, Tg mindestens 135 °C, ENIG, grüne Lötstoppmaske, weiße Beschriftung, bleifreie Verarbeitung. Zielkupfer außen 35 µm, innen bei den Vierlagenboards mindestens 17 µm. Für die Digitalplatinen symmetrischen JLCPCB-Standardvierlagenaufbau wählen und den tatsächlich angebotenen Herstelleraufbau mit dokumentieren. Die HF-Antenne befindet sich im Modul. Innenlagen und Antennenfreihaltung vollständig respektieren. Excellon-PTH/NPTH getrennt, Ursprung Gerber/Bohrung unverändert. CAD-Konturdatei ist für die CNC-Bearbeitung maßgeblich. Mechanik des Fertigers einschließlich Randstreifen, Nutzen und Fiduzials für dessen Prozess bestätigen. Die älteren Upstream-Kombipanels haben eine andere Bestückung und Kontur.

Sichtprüfung: ESP-Modulorientierung, ES8311 mit Pin 1, TLV9002 mit korrektem DSG-WSON und Massepad, WSON-Schaltregler, FF-Pin 1 und beide Übertrager mit weißer Markierung kontrollieren. Header spiegelbildlich gegenüberliegend an den Markierungen der beiden Platinen ausrichten, Sitz des unkodierten Steckers vor dem Einschalten bestätigen. Lotbrücken, offene Lötstellen, freies Antennenfeld und Röntgenbefund der nicht einsehbaren Anschlussflächen prüfen. Alle als DNP markierten Positionen der Variante freilassen.

Die Teile für den abnehmbaren Kabelsatz stehen in HARNESS.csv. Crimpreserve zusätzlich kalkulieren. Für den Kabelsatz passende JST-XH-Gegenstücke und die zum Leiterquerschnitt spezifizierten Crimpkontakte verwenden. Adern der beiden Audiokanäle jeweils verdrillen. Core J5/J7 und Audio J2/J3 sind Lötpunkte mit separater Zugentlastung. Am abgezogenen Kabelbaum jede Ader und die Kontaktmatrix im spannungsfreien Zustand prüfen. Unbekannte Anschlussbelegungen am konkreten Hörer anhand der Originalstation aufnehmen.

Erst die Digitalplatinen mit begrenztem Strom und einem passiven Hörerersatz betreiben, Spannungsversorgung und sichere Grundzustände prüfen. Danach den freigegebenen isolierten Laboradapter gemäß Abnahmeplan zuschalten. Falsche oder ungeklärte Bestückung und unerwarteter Durchgang am Öffner sperren den Feldanschluss. Die Dateien, Messgrößen und Freigabeschritte sind im Lieferpaket enthalten.

- [JST XH, Gehäuse und Crimpkontakte](https://www.jst.com/wp-content/uploads/2021/01/eXH-new.pdf)
- [Littelfuse 59140, zugehöriger Aktor 57140](https://www.littelfuse.com/products/sensors/speed-sensors/reed-sensors/59140)

Der DFM-Lauf kontrolliert Kupferlagen, Mindestleiterbreite, DRC-Kupferabstände, Via-Bohrung, Via- und PTH-Restringe. Der kleinste PTH-Restring auf dem vierlagigen Core beträgt 0,175 mm an dem unbestückten JP1. Tabelle und Einzelwerte stehen im Prüfpaket. [JLCPCB-Fähigkeiten für starre Leiterplatten](https://jlcpcb.com/capabilities/Capabilities)

Die CPL verwendet bei Bourns LM-NP und JST-XH den Mittelpunkt der Gehäusekontur auf F.Fab. Diese THT-Footprints haben den CAD-Ursprung auf Pin 1. Der Export berücksichtigt die platzierte Drehung und die Y-Richtung des Gerber-Koordinatensystems. Bei B0.1 liegt J1 deshalb bei X 20,750 / Y −6,525 mm und T1 bei X 35,810 / Y −31,350 mm. [JLCPCB-Definition für CPL-Koordinaten](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)
