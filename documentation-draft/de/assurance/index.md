# Prüfungen und Nachweise

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Prüfungen und Nachweise**
<!-- /Pfadanzeige -->

Ein grüner Test beantwortet eine konkrete Frage zum Code. Ob eine Änderung übernommen werden durfte, hängt von weiteren Dingen ab. Das Team muss den richtigen Plan freigegeben haben, die Änderungen müssen im erlaubten Umfang liegen und die vorgeschriebenen Prüfungen müssen zu dem Commit gehören, über den entschieden wurde. Dieser Bereich hilft dabei, diese Zusammenhänge am eigenen Auftrag zu prüfen.

## Welche Prüfungen sind vorgeschrieben?

**Was hat das Team vereinbart?** Die [Akzeptanzkriterien](acceptance.md) gehören zum Plan des einzelnen Auftrags. Beim Zahlungsbeispiel kann ein Test prüfen, ob die zweite Zustellung derselben Bestätigung eine zweite Buchung auslöst. Eine menschliche Abnahme kann zusätzlich verlangt werden, wenn das Team ein Ergebnis fachlich beurteilen muss.

**Warum geht der Auftrag nicht weiter?** Die [PR-Gates und zusätzlichen Prüfadapter](gates.md) untersuchen den tatsächlich entstandenen Änderungsvorschlag. Meldet die Umfangsprüfung etwa eine unerlaubt geänderte Datei, kann sie bereits vor der Testausführung sperren. Im [Kontrollregister](controls.md) lässt sich anschließend nachschlagen, welche Regel für den beobachteten Schritt gilt und welche Wirkung sie haben kann.

## Welche Nachweise tragen die Entscheidung?

- **Eine bereits übernommene Änderung untersuchen.** Im [Auditfall zum Ranglistenlauf](evidence.md#prüfprotokoll-zum-ranglistenlauf) beginnt die Prüfung mit dem Mergecommit. Von dort führt sie rückwärts zum geprüften Code, den CI-Ergebnissen, den menschlichen Entscheidungen und dem ursprünglichen Issue.
- **Die Herkunft einer Aussage prüfen.** Die [Auditspur](evidence.md#audit-und-herkunft) hilft zu klären, welches Ereignis S.A.M.U.E.L. verarbeitet hat und ob die gesicherten Einträge zusammenpassen. Das Git-Repository zeigt seinerseits, welcher Stand tatsächlich übernommen wurde.
- **Einen Sicherheitsbefund weiterverwenden.** Die Anleitung zu [Scannern, SARIF und Compliance](security.md) unterscheidet den Originalbericht eines Werkzeugs, den exportierten Befund und seine Zuordnung zu einem Rahmenwerk. Damit lässt sich entscheiden, welchen Beleg die zuständige Person noch braucht.

Wer beurteilen möchte, welche Fähigkeiten für das **Produkt insgesamt** bereits praktisch nachgewiesen sind, findet die belegten Läufe und ihre Bedingungen im [Produktstand](../overview/status.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#prüfungen-und-nachweise) |
