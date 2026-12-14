# Arbeitsanweisungen für Beiträge von Coding-Agenten

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Wie S.A.M.U.E.L. entwickelt wird](index.md) → **Arbeitsanweisungen für Beiträge von Coding-Agenten**
<!-- /Pfadanzeige -->

Diese Regeln gelten für die Mitarbeit am Produktrepository. Sie erläutern, wie ein Agent einen Entwicklungsauftrag übernimmt, prüft und zur menschlichen Entscheidung vorlegt. Die konfigurierbaren [Aufgabenprompts des Referenz-Workers](../operations/quellen/agent-prompts-and-instructions.md) betreffen dagegen die Laufzeit einer Installation.

## Vor der ersten Änderung

1. Repository, Arbeitsbranch, Commit und lokale Änderungen feststellen. Den erreichbaren Stand von `main` mit dem Checkout vergleichen.
2. Issue, Kommentare, vorhandene Pull Requests und bereits übernommene Korrekturen lesen. Festhalten, welcher Teil bereits umgesetzt ist und welcher Nachweis noch fehlt. Andere Änderungen im Arbeitsbaum gehören ihrem jeweiligen Auftrag.
3. Den betroffenen Weg im Code bis zur sichtbaren Wirkung verfolgen. Vorhandene Ports, Handler und Regressionstests prüfen. Die passende Prüfstufe vor der Umsetzung festlegen.

## Umsetzung und Review

Im eigenen Arbeitsbranch die bestehende Schnittstelle erweitern. Slices verwenden den gemeinsamen Core; Adapter werden bei der Initialisierung eingebunden. Bei neuen Ereignissen auch Audit-, OWASP- und AI-Act-Zuordnungen prüfen. Verhalten, Regressionstest und betroffene Dokumentation werden im selben Pull Request beurteilt. Auch bei unveränderter URL kann sich die Bedeutung eines Ergebnisses ändern.

In der eingerichteten Entwicklungsumgebung gelten folgende lokale Prüfungen:

```bash
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy samuel/ --ignore-missing-imports
.venv/bin/mypy --config-file mypy-tests.ini
.venv/bin/pytest -q
```

Bei Änderungen am Dashboard-JavaScript zusätzlich den ausgelieferten Scriptblock parsen und die betroffene HTTP-Ansicht prüfen. Bei Änderungen an einer Kontrolle den aktiven und den blockierenden Fall betrachten. Die Prüfungen im Pull Request dem konkreten Commit zuordnen.

## Wer entscheidet?

Zeigt ein Test eine Abweichung, lässt sich am Issue prüfen, ob die verlangte Korrektur bereits eindeutig beschrieben ist. Soll sich dagegen ändern, *wer* künftig freigeben darf, betrifft das eine Produktentscheidung. Sie gehört vor der Umsetzung zur zuständigen Person. Ein Agent kann den Unterschied am Code und in den Tests zeigen.

Routinefehler innerhalb des Auftrags untersucht der Agent selbst. Über eine neue Produktanforderung, erweiterte Berechtigungen, widersprüchliche Verträge oder mehrere fachlich unterschiedliche Architekturoptionen entscheidet der zuständige Mensch. Planabnahme, fachliche Bestätigung und menschlicher Merge bleiben unterscheidbare Handlungen.

Der Abschluss nennt Issue, Kandidatenstand, gegebenenfalls Lauf und Versuch, Prüfstufe, Ergebnis und offene Punkte. Im Repository stehen die Arbeitsanweisungen unter `.claude/CLAUDE.md`, der Beitragsweg in `CONTRIBUTING.md` und der Stufenablauf in `docs/governance/CURRENT_ENGINEERING_WORKFLOW.md`.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#arbeitsanweisungen-für-beiträge-von-coding-agenten) |
