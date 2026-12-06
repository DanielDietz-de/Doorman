# Prototypenfreigabe

Die Engineering-CI veröffentlicht pro geprüftem Commit einen GitHub-Actions-Artefaktsatz mit sieben separaten ZIPs, Commit-ID und SHA-256-Prüfliste. Die drei PCBA-Archive enthalten die einzeln hochzuladenden Gerber-/Bohrdateien, BOM, CPL und Fertigungsunterlagen. Der Download eines Artefakts löst keine Bestellung aus.

Für das GitHub-Prototypenrelease muss die physische Abnahme gemäß ABNAHME.md dokumentiert und Issue #3 als erledigt geschlossen sein. Der Betreiber entscheidet über die Bestellung, den Anschluss und die Freigabe. Die überprüfte öffentliche Fassung des Abnahmevermerks enthält weder Standortdaten noch Zugangsdaten, Innenraumfotos oder Personenaufnahmen.

Als einzigen Nutzdatenunterschied zum physisch geprüften Commit über einen reviewed PR `engineering/qualification/physical.json` einchecken. Erforderliche Felder sind `tested_commit` (volle Git-ID), `issue` (3), `verified_handset`, `pcb_revision`, `evidence_reference`, `operator_approval_reference`, `result` (passed) und `scope` (prototype). Messwerte mit den vorgegebenen Grenzwerten müssen aus der referenzierten Evidenz nachvollziehbar sein.

Erst nach erfolgreichem Push-CI für diesen integrierten Freigabestand einen Tag der Form `siedle-s0.1-prototype.1` auf den Commit setzen. Der Workflow validiert Tag, integrierte Historie, Abnahme, Prüflauf, Artefaktsatz und Hashes. Nur der letzte GitHub-hosted Job erhält das kurzlebige Schreibrecht zum Anlegen des ausdrücklich gekennzeichneten Prereleases. Die Pipeline veröffentlicht exakt die zuvor geprüften CI-Dateien.
