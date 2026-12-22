# Akzeptanzkriterien und Testausführung

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Prüfungen und Nachweise](index.md) → **Akzeptanzkriterien und Testausführung**
<!-- /Pfadanzeige -->

[Mein Auftrag steht](../workflows/stopp.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Der Plan beschreibt vor der Umsetzung, woran das Team die Erfüllung einer Anforderung erkennen kann. Gate 11 benötigt passende Ergebnisse für den tatsächlichen Kandidaten. Eine erfolgreiche Planprüfung allein liefert kein Testergebnis.

## Die sieben Prüftypen

| Kriterium und Zweck | Was wird von wem geprüft? | Ergebnis und wichtigste Grenze |
| --- | --- | --- |
| DIFF · vereinbarte Datei geändert | Der Verifier gleicht den kanonischen Pfad mit der vollständigen Dateiliste zwischen Base und Head ab. | Belegt Änderung am Pfad, nicht die fachliche Richtigkeit des Inhalts. |
| EXISTS · erwartetes Artefakt vorhanden | Der Verifier sucht den angegebenen sicheren Pfad im ausgecheckten Kandidaten. | Vorhanden, fehlt oder Argumentfehler. Keine inhaltliche Validierung. |
| GREP · erwarteter Text enthalten | Der Verifier sucht ein Literal über die unterstützten Code- und Konfigurationsdateien des Kandidaten. | Fund oder fehlender Fund. Kein Pfadparameter, keine semantische Verhaltensprüfung. |
| GREP:NOT · unerwünschter Text fehlt | Dieselbe Suche prüft die Abwesenheit des Literals im untersuchten Bestand. | Jeder Treffer widerlegt das Kriterium. Die Aussage reicht nur so weit wie der Suchumfang. |
| IMPORT · Modul lässt sich laden | Ein frischer Python-Prozess importiert das Modul im Kandidaten mit begrenzter Prozessumgebung. | Exitstatus bzw. Fehler. Der Import kann Kandidatencode ausführen. |
| TEST · benannte Anforderung testen | Ein zugelassener Runner führt den zum Vertrag passenden Selektor aus. Planung und Doctor prüfen dessen Eignung zuvor ohne Testlauf. | Gebundenes Ergebnis bzw. Fehler. Kein stiller Ersatz durch einen Gesamtsuitenlauf oder eine andere Toolchain. |
| MANUAL · fachliches Urteil einholen | Ein autorisierter Mensch bestätigt über das SCM die konkrete Kriterien-ID für Vertrag und Head. Der Core prüft Akteur und Quellenidentität. | Gültiger Beleg oder weiterhin `manual_pending`. Checkboxen und Modellurteile erfüllen das Kriterium nicht. |

## Welches Ergebnis trägt das Kriterium?

Im Workflow zuerst das Kriterium im freigegebenen Plan und den geprüften Commit vergleichen. Der Status erklärt anschließend, was die zuständige Person aus diesem Lauf ableiten kann.

| Anzeige | Was bedeutet das für die Abnahme? |
| --- | --- |
| `passed` | Der passende Prüfer hat die vereinbarte Bedingung für diesen Stand bestätigt. Das Ergebnis gilt im Umfang dieses Kriteriums. |
| `failed` oder `error` | Im ersten Fall ist die geprüfte Bedingung nicht erfüllt. Im zweiten Fall gab es bei der Prüfung selbst ein Problem. Den Befund lesen, bevor das Team über eine Codeänderung entscheidet. |
| `missing_evidence` oder `manual_pending` | Ein passender Nachweis fehlt oder die vorgesehene menschliche Entscheidung steht noch aus. Für die manuelle Abnahme den [im Issue ausgegebenen Kommentar](../workflows/plan-approval.md#manuelles-kriterium-abnehmen) für Kriterium, Vertrag und Commit verwenden. |
| `not_applicable` | Die Prüfung ist für diesen Fall als nicht anwendbar ausgewiesen. Daraus lässt sich kein positives Ergebnis für ein Pflichtkriterium ableiten. |

## Test auswählen und auswerten

Im Plan einen konkreten Testfall mit zulässigem Selektor benennen. Die Testpolicy und die Projektmarker bestimmen, welcher Runner in Betracht kommt. Die verfügbare Toolchain am Projekt prüfen, etwa Pytest, Jest, Go, Cargo oder Maven. Ein fehlendes Programm bleibt ein technischer Befund. Der Runner prüft den Kandidaten in einer separaten Arbeitskopie. Für IMPORT und TEST gilt eine bereinigte Prozessumgebung ohne allgemeine Benutzer-, Ressourcen- oder Netzwerkisolation.

> **Im fiktiven Zahlungsauftrag** prüft ein Test, wie viele Buchungen nach der zweiten Zustellung derselben Bestätigung vorliegen. Ein zweiter Test prüft, ob eine tatsächlich zweite Zahlung eine zweite Buchung auslöst. Beide Ergebnisse müssen zum vorgelegten Commit passen. `EXISTS` für die Testdatei belegt nur, dass die Datei vorhanden ist.

[Verifier, Selektoren und Runner](../reference/quellen/readme-technical.md#10-akzeptanzkriterien-verifier) · [Sicherheits- und Scannergrenzen](security.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#akzeptanzkriterien-und-testausführung) |
