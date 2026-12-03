# Projekt-CI und zugehöriger Änderungsstand

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Einrichten und betreiben](../index.md) → [Betriebsreferenzen](index.md) → **Projekt-CI und zugehöriger Änderungsstand**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: be6fd7ae9cce00abb637601bcf7c22c8edcaeb4b -->
<!-- Originaldatei: docs/CI_RUNNER_OPERATIONS.md -->

Fachauszug aus `docs/CI_RUNNER_OPERATIONS.md`.

<!-- Anfang Originaltext -->

## Freigegebener Vertrag

Im S.A.M.U.E.L.-Repository prüfen zwei Python-Jobs den Beitrag. Der anschließende Pflichtjob prüft Build, Typen und Zusatzabhängigkeiten. Die [Testumgebung](../../projektentwicklung/testumgebung.md#welche-tests-laufen-am-beitrag) erklärt die Jobs und ihre Reihenfolge. In einem angebundenen Zielprojekt bestimmt dessen eigener Workflow die Prüfungen. Ein grüner Lauf bezieht sich auf seinen Commit. Für die Übernahme gelten die erforderlichen Statuskontexte und der Branchschutz des SCM.

## Einen CI-Status zuordnen

Im Pull Request den aktuellen Head mit dem Commit des Prüflaufs vergleichen. Lauf, Job und Ergebnis getrennt betrachten. Ein früherer erfolgreicher Lauf beantwortet die Frage nach einem neuen Head nicht. Der Gitea-Actions-Leser kann einen vorhandenen Lauf zuordnen. Fachbefunde eines externen Scanners verbleiben beim Scanner, soweit kein eigener Anschluss sie verarbeitet.

[CI-Beobachtung und externe Anschlüsse](../../development/integrations.md) · [Review und Merge beurteilen](../../workflows/review.md)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Störungen anhand des betroffenen Schritts untersuchen](../diagnostics.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#projekt-ci-und-zugehöriger-änderungsstand) |
