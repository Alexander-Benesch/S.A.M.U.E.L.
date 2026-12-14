# Wie S.A.M.U.E.L. entwickelt wird

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Wie S.A.M.U.E.L. entwickelt wird**
<!-- /Pfadanzeige -->

Diese Seite beschreibt die Arbeit am Projekt S.A.M.U.E.L. Sie richtet sich an Leser, die verstehen möchten, wie eine Änderung am Produkt vom Vorschlag in eine neue Version gelangt.

## Wo ich S.A.M.U.E.L. entwickle

Ich entwickle S.A.M.U.E.L. lokal. Den Quellcode, die Issues und die Pull Requests verwalte ich auf meiner eigenen Gitea-Instanz. Dort laufen auch die automatisierten Prüfungen. Auf GitHub veröffentliche ich von Zeit zu Zeit einen Snapshot. Er zeigt den Quellcode zum Zeitpunkt der Veröffentlichung. Für meine internen Testinstallationen verwende ich Docker-Images aus dem jeweiligen Release.

## An der Entwicklung mitwirken

Unterstützung ist willkommen. Das kann ein Fehlerbericht mit nachvollziehbaren Schritten sein, ein eigener Codebeitrag mit einem passenden Test oder Guthaben für die Modellaufrufe in den Entwicklungstests. Wenn aus einzelnen Beiträgen eine gemeinsame Entwicklung wird, bin ich auch dafür offen, die laufende Projektarbeit auf GitHub zu verlegen.

## Vom Vorschlag zum überprüfbaren Beitrag

Wer ein Problem meldet, hilft mir besonders mit dem beobachteten Verhalten und dem Ergebnis, das eigentlich hätte auftreten sollen. So lässt sich vor einer Änderung entscheiden, welcher Test den Unterschied sichtbar macht. Im späteren Pull Request kann ein Reviewer dann denselben Fall am geänderten Code nachprüfen.

Ein Issue beschreibt die gewünschte Änderung und das erwartete Verhalten. Ein Beitrag auf einem eigenen Git-Branch enthält die Änderung und passende Tests. Der Pull Request macht den Unterschied zum bisherigen Produktstand sichtbar. Reviewer können Code, Prüfergebnisse und die Auswirkungen auf vorhandene Schnittstellen gemeinsam beurteilen.

## Wo laufen die Tests?

Die [Testumgebung mit Gitea, Runner, Jobimage und Proxmox-Gast](testumgebung.md) erklärt, wie ein Beitrag geprüft wird, welcher Stand in der CI läuft und welche zusätzliche Umgebung eine Releaseabnahme benötigt.

## Vom geprüften Code zur installierten Version

Die Projekt-CI prüft den betreffenden Code-Stand. Nach der Übernahme ist die Änderung im Produktrepository enthalten. Erst ein Release bindet daraus gebaute Artefakte an eine Version. Der Betreiber entscheidet gesondert über den Wechsel seiner Installation. Aus einem bestandenen Test oder einem übernommenen Pull Request allein lässt sich der Stand einer Installation daher nicht ableiten.

Für die praktische Arbeit an einem Anschluss führen [Adapter und Erweiterungen](../development/index.md) zu Schnittstellen, Eingaben, Ergebnissen und Tests. Den Ablauf für die eigene Installation beschreibt der [Versionswechsel](../operations/maintenance.md).

## Arbeitsunterlagen des Projekts

| Aufgabe | Einstieg |
| --- | --- |
| Einen Auftrag als Coding-Agent übernehmen | [Arbeitsanweisungen, Prüfungen und Entscheidungsgrenzen](agenten.md) |
| Einen Releasekandidaten vorbereiten und die Auslieferung nachweisen | [Interner Releaseprozess und Abnahme](release.md) |
| Einen End-to-End-Nachweis beurteilen | [Teststufen, Golden-Probe und formale Abnahme](golden-tests.md) |

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#wie-samuel-entwickelt-wird) |
