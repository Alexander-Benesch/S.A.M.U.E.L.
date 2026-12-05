# Archiv und Entwicklungshistorie

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Archiv und Entwicklungshistorie**
<!-- /Pfadanzeige -->

Hier ist eine Entscheidung dokumentiert, die den heutigen Installationsweg erklärt. Der Einstieg in die [aktuelle Architektur](../development/architecture.md) und die [technischen Verträge](../reference/contracts.md) liegt in den jeweiligen Produktbereichen.

## Warum eine Installation eine Codebasis bindet

Im November 2026 wurde im Entwicklungsauftrag #1090 zwischenzeitlich ein Wechsel mehrerer Projekte in einer Installation erwogen. Die abschließende Betreiberentscheidung legte eine Installation pro Codebasis fest. Das Dashboard bereitet die Bindung vor. Der Betreiber bestätigt sie lokal und startet die Laufzeit ausdrücklich. Dashboard und Laufzeit benötigen dafür keinen Docker-Socket.

## Zur heutigen Bedienung

Wer heute eine Installation einrichtet, benötigt vor allem das Zielrepository und die dazu passende lokale Arbeitskopie. Die folgende Anleitung führt durch diese Zuordnung. Die historischen Unterlagen weiter unten erklären, wie die damalige Entscheidung zustande kam.

[Projekt einrichten und starten](../getting-started/setup.md) · [Instanz und Zielrepository prüfen](../operations/project.md)

Die damalige Entscheidung ist in der [Entscheidungshistorie zum Containerbetrieb](https://github.com/Alexander-Benesch/S.A.M.U.E.L./blob/v2.0.0a52/docs/CONTAINER_RELEASE_OPERATIONS.md#entscheidungshistorie-und-verbindliche-grenze) dokumentiert.

## Archivverzeichnis

Das [Archivverzeichnis im Repository öffnen](../../../docs/archive/). Es enthält datierte Momentaufnahmen. Die Dateien lassen sich im Checkout auch direkt unter `docs/archive/` lesen.

| Auswahl aus dem Archiv | Inhalt |
| --- | --- |
| `CURRENT_PRODUCT_STATUS_2026-10-11.md` | Früherer Stand von Installation, Releases und Abnahmen. |
| `SAMUEL_V2_UMSETZUNGSPLAN.md` | Ursprünglicher Umsetzungsplan für Version 2. |
| `SELF_MODE_PROMPT_QUALITY_MEMO.md` | Frühere Untersuchung der Promptqualität im Self-Mode. |
| `reader-history-2026-10-11/` | Frühere Fassungen der Installations-, Versions- und Qualifikationsunterlagen. |

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#archiv-und-entwicklungshistorie) |
