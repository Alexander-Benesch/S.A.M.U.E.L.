# Vom Wunsch zum prüfbaren Auftrag

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Vom Wunsch zum prüfbaren Auftrag**
<!-- /Pfadanzeige -->

Ein Fehlerbericht sagt, was schiefläuft. Bevor der Worker Quellcode ändert, braucht das Team eine Antwort auf zwei weitere Fragen. Welche Teile des Projekts darf er bearbeiten? Und woran erkennt das Team später, dass die Änderung das gewünschte Verhalten hat? Der veröffentlichte Plan hält beides fest. Alle Beteiligten können ihn im Issue lesen, bevor jemand über die Umsetzung entscheidet.

## Einen Auftrag planen

Das Issue beschreibt das gewünschte Ergebnis. Aus seinem Inhalt und dem geprüften Ausgangsstand erstellt der Planer einen Vorschlag, den das Team vor der Umsetzung im Issue lesen kann.

Die Planung legt fest, **was geändert werden soll, welche Dateien oder Bereiche zulässig sind und welche Kriterien den Erfolg belegen sollen**.

### Rückfragen an die Planfassung binden

Bei unklaren Anforderungen kann der Planer gezielte Rückfragen stellen. Für die Freigabe ist die konkrete Planfassung maßgeblich.

Der Planer prüft den Bezug der Dateien zum Issue und zur Ausgangsrevision sowie die Eignung der Testkriterien. Er kann in höchstens zwei Runden nachfragen. Ändern sich Auftrag, Antwort oder Ausgangsstand, kann S.A.M.U.E.L. die Umsetzung vor der ersten Codeänderung anhalten.

### Ein Auftrag mit zwei möglichen Auslegungen

> **Im fiktiven Zahlungsauftrag** fragt der Planer, woran die Anwendung eine erneut zugestellte Bestätigung erkennt. Das Team benennt im Issue das Merkmal, das dieselbe Zahlung identifiziert. Jetzt lassen sich zwei Fälle in den Plan schreiben. Eine erneute Bestätigung derselben Zahlung ergibt insgesamt eine Buchung. Eine tatsächlich zweite Zahlung ergibt eine weitere Buchung.

### Sieben Arten von Akzeptanzkriterien

Welches Kriterium passt, hängt von der Anforderung ab. Geht es darum, dass eine Datei ausgeliefert wird, lässt sich ihre Existenz prüfen. Geht es um das Verhalten beim Buchen, muss ein Test genau dieses Verhalten auslösen und das Ergebnis vergleichen. Braucht es darüber hinaus ein fachliches Urteil, kann der Plan festlegen, was eine berechtigte Person am Ergebnis prüfen soll.

| Kriterium | Bedeutung |
|---|---|
| `DIFF` | Eine vereinbarte Datei wurde geändert. |
| `EXISTS` | Eine erwartete Datei oder ein Artefakt ist vorhanden. |
| `GREP` | Ein vorgegebener Text ist im untersuchten Bestand enthalten. |
| `GREP:NOT` | Ein unerwünschter Text ist im untersuchten Bestand nicht enthalten. |
| `IMPORT` | Ein bestimmtes Python-Modul kann importiert werden. |
| `TEST` | Ein benannter Test wird mit dem vorgesehenen Runner ausgeführt. |
| `MANUAL` | Ein berechtigter Mensch bestätigt ein fachliches Kriterium. |

## Kriterien und Abnahme

Ein berechtigter Mensch gibt die veröffentlichte Planfassung im vorgesehenen SCM-Verfahren frei. Bei einem manuellen Kriterium entscheidet er später über das vereinbarte Ergebnis am konkreten Commit. Nach einem neuen Commit prüft S.A.M.U.E.L., welche Nachweise für diesen Stand gelten.

Die Art des Kriteriums bestimmt auch seine Aussagekraft. Eine vorhandene Datei beweist beispielsweise nicht, dass deren Inhalt fachlich korrekt ist.

**Planfreigabe, fachliche Abnahme des Ergebnisses, Review und Merge sind eigenständige Entscheidungen.**

[Planung und Klärung](../workflows/quellen/pipeline-planning.md) · [Akzeptanzkriterien](../reference/quellen/readme-technical.md#10-akzeptanzkriterien-verifier)

## Anwendung und Referenz

[Plan lesen und entscheiden](../workflows/plan-approval.md) · [Funktionsübersicht](features.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#vom-wunsch-zum-prüfbaren-auftrag) |
