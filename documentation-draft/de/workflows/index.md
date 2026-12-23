# Aufträge bearbeiten

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Aufträge bearbeiten**
<!-- /Pfadanzeige -->

[Vom leeren Dockerhost bis zum geprüften Merge](../getting-started/pilot.md) · [Mein Auftrag steht](stopp.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Ein Auftrag beginnt mit einer Beobachtung, die jemand im Projekt ändern möchte. Im Zahlungsbeispiel landet eine Buchung doppelt im System, wenn der Zahlungsdienst seine Bestätigung erneut sendet. Daraus wird erst dann eine brauchbare Arbeitsgrundlage, wenn im Issue auch der zweite Fall steht. Zwei tatsächlich verschiedene Zahlungen müssen weiter zu zwei Buchungen führen.

## Einen Auftrag vorbereiten und entscheiden

1. [**Issue anlegen und Auftrag starten.**](run.md) Das Team beschreibt das heutige und das gewünschte Verhalten. Es entscheidet, ob es genau dieses Issue starten möchte oder ob Watch geeignete Aufträge auswählen soll. Das Workflowprofil bestimmt unter anderem, wann der Worker auf eine menschliche Freigabe wartet.
2. [**Den Plan lesen und offene Fragen klären.**](plan-approval.md) Im Issue schlägt der Planer die betroffenen Dateien und die Kriterien für die spätere Prüfung vor. Im Standardablauf entscheidet eine berechtigte Person, ob diese Fassung den Auftrag trifft. Erst danach beginnt die Codebearbeitung.
3. [**Änderung und Prüfergebnisse ansehen.**](review.md) Der Worker erstellt eine prüfbare Fassung des Codes. S.A.M.U.E.L. vergleicht ihren Umfang mit dem Plan und prüft die vereinbarten Kriterien. Verlangt der Plan eine fachliche Abnahme, bestätigt die zuständige Person [das Ergebnis für diesen Commit](plan-approval.md#manuelles-kriterium-abnehmen).
4. [**Den Pull Request abschließen.**](review.md#merge-oder-blockade) Im Pull Request kommen die Prüfung des Codeunterschieds, die Projekt-CI und die Regeln für den Zielbranch zusammen. Nach der Übernahme hält Git den neuen Stand fest. Bei einer Blockade bleibt nachvollziehbar, welche Bedingung noch offen ist.

## Fehler behandeln und Sonderfälle bearbeiten

Wer einen laufenden Auftrag übernimmt, öffnet im Dashboard unter **Workflow** den Versuch zur Issue-Nummer. Steht dort eine Entscheidung aus, geht es beim zugehörigen Plan oder Kriterium weiter. Bei einem Fehler hängt der nächste Schritt davon ab, was bereits geschehen ist.

- Der Code erfüllt ein geeignetes Kriterium noch nicht. Ein [Reparaturversuch mit Healing](recovery.md#healing) kann eine neue Fassung zur Prüfung liefern.
- Das Team würde heute einen anderen Plan freigeben. [Replan](recovery.md#replan) führt zu einem Ersatzplan und einer neuen Entscheidung.
- Bei der Übergabe an Git ist die Verbindung abgebrochen. Vor einem [Wiederanlauf mit Resume](recovery.md#resume) prüft der Betreiber, ob der Commit oder Pull Request bereits vorhanden ist.

Aufträge am Quellcode von S.A.M.U.E.L. selbst haben ein eigenes Profil. Der Betreiber hat den Einsatz dieses [Self-Mode](run.md#self-mode) bis zur Stabilisierung zurückgestellt.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  | [Weiter · Auftrag anlegen und starten](run.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#aufträge-bearbeiten) |
