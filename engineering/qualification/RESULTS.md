# Nachweisumfang S0.1

| Prüfung | Ausgangsstand | S0.1 |
|---|---|---|
| Core, KiCad ERC / DRC / unverbundene Elemente / Schaltplanabweichungen | 14 / 1 / 0 / 1 | 0 / 0 / 0 / 0 |
| Audio, gleiche Prüfungen | 28 / 24 / 16 / 0 | 0 / 0 / 0 / 0 |
| Höreradapter, gleiche Prüfungen | Neuentwicklung | 0 / 0 / 0 / 0 |
| Bestückung Core / Audio / Adapter | Referenzvarianten für den TCS-Bus | 24 / 41 / 58 bestückte Referenzen |
| Audio im linearen AC-Ersatzmodell | Ausgang mit 150 Ω und 2,2 µF je Zweig | 24 Läufe für den Ausgang und 16 für die Übertragerpfade |
| Nichtlineares TI-Makromodell des TLV9002 | Alte RC-Werte als direkter Vergleich | 12 Kombinationen aus Spannung, Temperatur, Last und Frequenz sowie 1 Vergleichslauf. Bei 1 kHz, 300 Ω, 3,10 V und 40 °C gewinnt die neue RC-Bestückung 3,83 dB am modellierten Lastwiderstand. |
| Rechnerischer Öffnerimpuls | – | 293,99–324,92 ms am Timer, Relaismechanik gesondert messen |
| Passung | Einzelplatinen | FreeCAD prüft 59 Adapter-, 140 Core- und 97 Audiokörper bei nominaler Stecktiefe |
| Softphone-Protokollmodell | – | 3 Szenarien je 3 Wiederholungen mit festem Seed |
| Home Assistant auf DEV-002 | – | 32 ausgeführte Laufzeittests, einschließlich ESPHome-Aktionskorrelation und Duplex-RTP mit lokalen Softwaregegenstellen |

Der Build kompiliert die reale ESP32-S3-Firmware, prüft die Controller-Zustände, personalisiert ein Testimage und liest die Daten mit dem C++-Decoder des Geräts zurück. Für jedes veröffentlichte CI-Artefakt gelten die mitgelieferten Prüfsummen und die vollständige Commit-ID. KiCad-Exporte und Compiler können Zeitstempel enthalten. Die Prüfliste identifiziert den jeweiligen Build. Die Home-Assistant-Tests verwenden den echten Integrationscode in einer isolierten Instanz und lokale Testgeräte. Die CI-Stufe ist in jedem Build erneut auszuführen.

Die CAD-Passprüfung berücksichtigt die nominellen Bauteilmodelle. Die Messungen am konkreten Originalhörer, die Hörerpriorität am realen Relais, beide Sprachrichtungen, Echo, Funkreichweite, Erwärmung und mobile Bedienung im Betrieb stehen aus. Die bislang vermutete Innenstation ist eine HTS 711-01 W. Der Abnahmeplan beschreibt die Grenzwerte; Issue #3 verfolgt den Freigabenachweis.
