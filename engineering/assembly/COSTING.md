# Prototypenkalkulation

Kalkulationsstand 6. Dezember 2026. Annahme: fünf vollständige Gerätesätze mit je einer Core-, Audio- und Adapterplatine, drei getrennte Standard-PCBA-Aufträge, ein gemeinsamer Versand. Keine eigene Mehrfachnutzen-Platte. Das ermöglicht getrennten Funktionstest und Nachfertigung. Kaufmännische Werte sind Schätzungen ohne verbindlichen Warenkorb.

| Kostenposten | Fünferlos |
|---|---:|
| Bestückte Teile gemäß BOM, Einzelstückpreise ohne Mengenrabatt | 229,18 USD |
| Einrichtung und Schablonen, Core beidseitig, Audio und Adapter einseitig | 135,08 USD |
| Bestückungszuführung, Richtwert 45–55 unterschiedliche Positionen über drei Aufträge | 69–85 USD |
| Standard-Handling und gegebenenfalls Vorrichtungen, drei Lose | 45–95 USD |
| Unbestückte Leiterplatten, Röntgen, Lötstellen, Handarbeit, Verpackung und Komponentenreserve | 55–125 USD |
| Gemeinsamer Versand nach Deutschland, angenommen | 25–55 USD |
| **Platinensätze zusammen, vor Einfuhrabgaben** | **558–725 USD** |

Bei einem ausdrücklich angenommenen Kurs von 0,90 EUR/USD und 19 % Zuschlag für die Einfuhrumsatzsteuer ergibt das rund **120–155 EUR pro Platinensatz**. Expressdienst-Abwicklung, abweichende Wechselkurse und Nachbeschaffungspreise ändern diesen Wert. Pro installiertem Satz zusätzlich 12–25 EUR für ein fertiges isoliertes 5-V-Netzteil, 12–30 EUR für Gegenstecker, Kontakte, Kabel, Auflagekontakt und Magnet, 4–12 EUR für Gehäusematerial und Schrauben ansetzen. Ergibt rund **148–222 EUR pro Gerät** bei vorhandenem nutzbarem NSC 602. Bei erforderlicher Neuanschaffung des NSC weitere etwa 115–160 EUR vorsehen, insgesamt **263–382 EUR**. Betreiberarbeitszeit und Laborausrüstung sind separat zu kalkulieren.

Bei fünf Geräten verlangt U2 fünf LTC6993IS6-2#TRMPBF, der JLC-Katalog meldete eines. Der Audiostecker C3294446 war viermal verfügbar, von C7836 wurden vier bei zehn benötigten Puffern gemeldet. Auch ein Einzelprototyp benötigt eine erneute Bestätigung des Lagerbestands und der Fertigungsreserve. JLC-Vorbeschaffung, Global Sourcing oder Beistellung erfordern eine freigegebene Bestellung und Bestätigung des exakten MPN. Keine automatische Alternativbestückung für Timer, Relais, Schmitt-Puffer, Übertrager oder Stapelstecker.

Der reproduzierbare Rechenweg liest die tatsächlich bestückten Referenzen, den Stand der Teileliste und die CPL. Aufruf: `python3 engineering/assembly/cost.py /pfad/zur/assembly --count 5`.

- [JLCPCB Standard-PCBA-Preise und Lötstellenkosten](https://jlcpcb.com/help/article/pcb-assembly-price)
- [Siedle NSC 602-0](https://www.siedle.de/de-de/produkte/nsc-602-0-nebensignal-controller/)
- [Deutsche NSC-602-Angebote](https://www.idealo.de/preisvergleich/OffersOfProduct/729511_-nebensignalcontroller-nsc-602-0-siedle.html)
- [Stückpreise, MPN und Quellen](../sourcing/jlcpcb-2026-12-06.csv)
