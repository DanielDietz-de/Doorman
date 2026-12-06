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


## Zusätzliche Laborplatine B0.1

Die 27 bestückten Positionen kosten nach der Stückliste 7,11 USD je Platine. Ein einseitiger Standardauftrag trägt zusätzlich geschätzt 33,77 USD für Einrichtung und Schablone je Los. Bei fünf Stück sind dies 69,32 USD vor Leiterplatten, Zuführung, Handbestückung und Versand. Zusammen mit den drei S0.1-Platinen ergeben sich für fünf vollständige Laborsätze 264,75 USD Bauteile und 168,85 USD Einrichtungen/Schablonen. Die dokumentierten Engpässe an Core und Höreradapter gelten auch für diesen Aufbau.

Für **ein einzelnes B0.1-Labormuster** bei bereits vorhandenem S0.1-Satz sind 7,11 USD Bauteile, 33,77 USD Einrichtung sowie modellhaft 25–70 USD für Mindestmenge der Rohplatinen, Zusatzpositionen und Mischbestückung anzusetzen. Das ergibt rund 66–111 USD vor Versand und Einfuhr. Bei angenommener separater Lieferung für 25–55 USD und den oben genannten Kurs-/Steuerannahmen sind das rund 97–178 EUR zuzüglich etwa 12–30 EUR für neue Gegenstecker, externe Taster, Kabel, Kleinmaterial und Wanne. Damit liegt die Zusatzbaugruppe in der Größenordnung 109–208 EUR. Für fünf B0.1 im gemeinsamen Versand den Mehraufwand je Los mit 35–90 USD zusätzlich zu den 69,32 USD veranschlagen. Insgesamt ergeben sich mit den drei S0.1-Platinen, früheren Installationsmaterialien und den zusätzlichen 12–30 EUR je Wanne/Kabelsatz rund 182–286 EUR pro komplettem Laborsatz bei fünf Sätzen. Für diese Variante ist kein NSC eingeplant. Für den späteren Originalvergleich wurden für gebrauchte HTS 711-01 rund 45–69 EUR vor Versand angeboten. Die Kalkulation setzt 50–80 EUR einschließlich angenommenem Versand je Spender an. Vollständigkeit von Hörer, Kabel und Gehäuse sowie Funktionszustand vor einer Beschaffung bestätigen. [Vergleichsangebote vom 6. Dezember 2026](https://www.kleinanzeigen.de/s-siedler-711/k0) Die Laborprüfung mit Ersatzlasten erfordert kein Spenderbudget. Preise sind eine Modellrechnung ohne verbindliches Lieferangebot.
