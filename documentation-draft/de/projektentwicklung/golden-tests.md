# Teststufen, Golden-Probe und formale Abnahme

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Wie S.A.M.U.E.L. entwickelt wird](index.md) → **Teststufen, Golden-Probe und formale Abnahme**
<!-- /Pfadanzeige -->

Ob ein Test ausreicht, hängt davon ab, was das Projekt mit ihm belegen will. Ein Unit-Test kann prüfen, wie der Code eine Freigabemeldung verarbeitet. Für einen Betreiber ist außerdem wichtig, ob eine echte Person im angebundenen Git-Dienst den richtigen Plan freigeben kann und danach genau eine Umsetzung beginnt. Ein zusammenhängender Probelauf macht diese Übergänge sichtbar.

Im Projekt bezeichnet **Golden-Probe** den vorgesehenen Durchlauf am endgültigen Entwicklungskandidaten. Die formale Abnahme betrachtet später das tatsächlich veröffentlichte Paket auf einer frischen Installation. Zu einem Prüfergebnis gehört deshalb immer die Angabe, welche Fassung in welcher Umgebung lief.

| Prüfstufe | Gegenstand und Aussage |
| --- | --- |
| Regression und Integration | Funktionen, Komponenten und Übergänge am getesteten Commit. Die Projekt-CI prüft den normalen Beitrag. |
| Development-E2E | Frischer, isolierter Entwicklungsfall über die öffentlichen Bedienwege. Positivfall bis zum Ergebnis und separater Negativfall mit erwarteter Blockade. |
| Development Golden Rehearsal | Zusammenhängender Durchlauf der vorgesehenen Q00–Q16-Strecke am endgültigen Kandidaten vor dem Tag für einen geplanten D0-Kandidaten. |
| Formal Golden/D0 | Neuer Prüfgegenstand auf einer frischen Installation des veröffentlichten, unveränderlichen Releases. Der Nachweis gehört zu genau diesen Artefakten. |

## Einen Golden-Lauf beurteilen

Vor Beginn Produkt- und Zielrevision, Artefakt-Digest, Modellrouten, Promptfassung, Policy, Berechtigungen und Versuch festhalten. Zugänge, benötigte Modellrouten, Runner, Webhook und Pflichtstatus über die vorgesehenen Betriebswege prüfen. Der positive Lauf führt vom Issue über menschliche Planfreigabe, Umsetzung, Gates, CI und Review zum menschlichen Merge und zur Kontrolle des Ergebnisses.

**Beispiel aus dem Prüfplan Q08.** Im positiven Fall setzt eine berechtigte Person am aktuellen Plan das Freigabelabel. Erwartet werden die Annahme für genau diese Planfassung und eine einzige Umsetzung. Eine wiederholte Zustellung darf keine zweite auslösen. Der separate Negativfall prüft die begründete Ablehnung und das Ausbleiben der Umsetzung.

## Abbruch, Wiederholung und Abnahme

Ein Fehler beendet den betreffenden Golden-Versuch. Im Protokoll bleiben Prüfgegenstand, Versuch, letzter Schritt, Ursache und Ergebnis erhalten. Produkt-, Testaufbau-, Provider- und Bedienfehler unterscheiden. Nach einer Korrektur zunächst die betroffene Grenze testen. Für die Golden-Aussage anschließend mit den gebundenen Eingaben einen vollständigen neuen Lauf durchführen. Erfolge aus mehreren Versuchen ergeben zusammen keinen Golden-Pass.

Der Abnahmebericht verbindet Auftrag, Plan, Änderungsstand, Prüfergebnisse, tatsächlich ausgeführte menschliche Entscheidungen und verbleibende Einschränkungen. Die persönliche Entscheidung trifft der Betreiber. Der normale Beitragsweg verlangt einen Golden-Lauf nur dort, wo der jeweilige Qualifikationsauftrag ihn vorsieht. Maßgebliche Quellen sind `docs/runbooks/TEST_AND_QUALIFICATION_RUNBOOK.md`, `docs/OPERATING_RULES.md` (R24) und `docs/VERSIONING.md`.

[Tests und Infrastruktur des Projekts](testumgebung.md) erläutert den Unterschied zwischen CI-Jobimage, sauberem Testgast und Produktrelease.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#teststufen-golden-probe-und-formale-abnahme) |
