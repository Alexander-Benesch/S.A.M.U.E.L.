# Auditspur, Herkunft und Integrität

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Auditspur, Herkunft und Integrität**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](../operations/debug.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Ein Team übernimmt eine Änderung. Einige Wochen später möchte jemand wissen, warum sie freigegeben wurde. Im Git-Verlauf findet sich der Code, im Issue der Auftrag und im Pull Request die Übernahme. Die Auditspur hilft dabei, die Schritte dazwischen wiederzufinden. Sie hält fest, welche Ereignisse S.A.M.U.E.L. zu diesem Auftrag verarbeitet hat, etwa die Freigabe einer Planfassung oder das Ergebnis einer Kriterienprüfung.

**Was kann das Team später belegen?** Angenommen, nach einem bestandenen Test kommt ein weiterer Commit in den Pull Request. Die Auditspur zeigt, dass der frühere Test stattgefunden hat. Ob sein Ergebnis eine Übernahme tragen darf, hängt davon ab, welcher Commit, welches Kriterium und welche Prüfregel im Nachweis stehen. Am Ende beantwortet das Quellverwaltungssystem, welcher Stand übernommen wurde. So kann auch eine am Auftrag unbeteiligte Person die Entscheidung überprüfen.

## Ereignisse entlang eines Auftrags lesen

Die lokale Auditspur hält erfasste Busereignisse in zeitlicher Folge fest. Anhand des Auftrags und der Korrelationskennung lässt sich vom beobachteten Versuch zur Entscheidung zurückgehen. Bei externen Schritten bestimmt der jeweilige Anschluss, welche Ergebnisse überhaupt beobachtet werden.

Dazu können unter anderem Angaben zum verwendeten Modell, zur Planfassung, zum Änderungskandidaten, zu Prüfergebnissen und zu menschlichen Bestätigungen gehören.

Für die Herkunft sind drei Fragen wichtig.

- **Welcher Versuch?** Die Korrelationskennung verbindet die erfassten Ereignisse desselben Ablaufs.
- **Welcher Stand?** Die Planfassung und der Akzeptanzvertrag bezeichnen die vereinbarte Änderung. Die Git-Revision zeigt, welcher Code tatsächlich geprüft wurde.
- **Wer hat entschieden?** Die angenommene Planfreigabe gehört zur Planfassung. Bei der späteren manuellen Abnahme müssen auch das Kriterium und der geprüfte Commit übereinstimmen. Eine zeitlich benachbarte Meldung allein stellt diese Zuordnung nicht her.

### Integrität der Auditspur prüfen

Die Auditspur kann mit einer HMAC-basierten Integritätssicherung betrieben und anschließend geprüft werden. Beim Prüfen werden die verketteten Einträge mit dem zugehörigen Schlüssel überprüft. Änderungen an gesicherten Einträgen können so erkannt werden. Der Befund betrifft die Integrität der erfassten Daten; für die Frage, ob ein Merge stattgefunden hat, bleibt das SCM-Ergebnis maßgeblich.

Für die Untersuchung den betroffenen Zeitraum und das gesicherte Logsegment bestimmen. Vor einer Bestandsaufnahme zuerst mit `samuel resume list --json` die offenen Zwischenstände und mit `samuel resume inspect CHECKPOINT_KEY --json` die Zuordnung lesen. Ersetze `CHECKPOINT_KEY` durch den konkreten Schlüssel aus der Liste. Beide Befehle lesen ohne Start der Laufzeitumgebung. Bei `samuel replay`, `samuel audit verify` und `samuel dlq list` kann der Programmstart bei aktivierter automatischer Fortsetzung offene Vorgänge anstoßen. Das gilt auch dann, wenn die Wiedergabe selbst einen leeren Bus verwendet. `audit verify` kann außerdem den Qualifikationsstand festhalten und bei einem Fehler ein Ereignis auslösen. Mit dem ursprünglichen Schlüssel kann `samuel audit verify` die Verkettung prüfen. Ein fehlender Schlüssel lässt die Integritätsfrage offen. Bei einer gemeldeten Abweichung den Befund zusammen mit Segment und Lauf festhalten und die ursprüngliche Protokollfassung für die Untersuchung bewahren. [Eine Änderung vom Ergebnis bis zum Auftrag prüfen](../assurance/evidence.md#audit-und-herkunft)

### Modellherkunft und Commit-Signatur

Drei Angaben helfen bei unterschiedlichen Herkunftsfragen. Der Modellaufruf zeigt, welches Modell geantwortet hat. Ein Git-Vermerk kann die Modellbeteiligung am Commit ausweisen. Eine optional verlangte Git-Signatur und die Verkettung des Auditprotokolls lassen sich jeweils gesondert prüfen.

[Integrität der Auditspur untersuchen](../assurance/evidence.md#audit-und-herkunft)

**Eine erfolgreiche Integritätsprüfung bestätigt jedoch nicht automatisch, dass sämtliche externen Vorgänge vollständig erfasst wurden.**

## Ausgewählte Befunde als SARIF exportieren

Aus erfassten, OWASP-markierten Auditbefunden lässt sich eine SARIF-Ausgabe für Werkzeuge erzeugen, die dieses Austauschformat lesen. Der Export transportiert die vorhandenen Befunde samt ihrer Einordnung. Er führt keine neue Codeanalyse aus und bestätigt keine Ergebnisse eines externen Scanners.

Mit der ausgelieferten Auditkonfiguration schreibt der Dienst passende neue Ereignisse automatisch in eine SARIF-Datei. Auch bestimmte Ereignistypen wie `GateFailed` werden ohne OWASP-Markierung ausgegeben. Ein Eintrag enthält Regelkennung und Meldung, bei vorhandenen Daten auch Dateipfad, Issue oder Korrelationskennung. [SARIF-Datei finden, prüfen und weitergeben](../assurance/security.md#eine-sarif-datei-für-die-auswertung-bereitstellen)

## Sicherheit und Datenschutz

Sicherheitsbezogene Funktionen umfassen außerdem die vorhandenen Secret-Prüfungen, den Export ausgewählter Befunde als SARIF und technische Zuordnungen zu OWASP-Risikokategorien.

Weitere Dokumentations- und Konfigurationshilfen unterstützen die Einordnung von Datenschutz- und Complianceanforderungen.

Vor einer Modellanfrage können Filter konfigurierte Muster für personenbezogene Daten entfernen. Bekannte Geheimnismuster werden in unterstützten Auditfeldern geschwärzt. Die Aufbewahrungsregeln liefern bei Auslieferung einen Bericht. Die gesonderte Funktion zur Anonymisierung lokaler Protokolle kann Benutzerkennungen ersetzen. Ein allgemeiner Bedienweg über CLI oder API ist dafür nicht belegt. Das Umschreiben eines HMAC-gesicherten Protokolls verändert dessen Integritätsnachweis. [Datenschutz und Aufbewahrung](../assurance/quellen/dsgvo-vvt.md)

### Nachweise Frameworks zuordnen

Versionierte Zuordnungen können einzelne Nachweise mit OWASP, AI Act, CRA und GDPR in Beziehung setzen. Die Risikoklasse im Dashboard ist eine Betreiberangabe. [Geltung der Framework-Zuordnungen](../assurance/quellen/compliance-framework-mappings.md)

| Fragestellung | Was S.A.M.U.E.L. dazu liefert | Was der Leser prüft |
| --- | --- | --- |
| **DSGVO (GDPR)** – Welche Daten durchlaufen den Auftrag? | Datenminimierung und Schutz der Verarbeitung sind vorhandenen Mechanismen zugeordnet. Das Verzeichnis der Verarbeitungstätigkeiten beschreibt unter anderem Planung, Modellübermittlung und Audit. | Für das konkrete Projekt Datenkategorien, Empfänger, eingerichtete Filter und Aufbewahrung mit dem tatsächlichen Betrieb abgleichen. [Verarbeitungstätigkeiten](../assurance/quellen/dsgvo-vvt.md) |
| **EU AI Act** – Wo lassen sich Modellbeteiligung und menschliche Aufsicht nachvollziehen? | Die Zuordnung verbindet Ereignisse mit Themen wie Protokollierung, Transparenz und menschlicher Aufsicht. Die Anzeige berücksichtigt die für die Installation eingestellte Risikoklasse. | Den tatsächlichen Modellaufruf und die angenommene menschliche Entscheidung lesen. Die Risikoklasse ist eine Betreiberangabe. [Technische AI-Act-Unterlagen](../assurance/quellen/ai-act-technical-doc.md) |
| **OWASP** – Welcher Risikokategorie ist ein Ereignis zugeordnet? | Der Ereignistyp und gegebenenfalls seine Kategorie bestimmen die Zuordnung. Auch eine erfolgreich ausgeführte Kontrolle kann einen Risikobezug haben. | Vom Kategorienamen zum ursprünglichen Ereignis, Ergebnis und betroffenen Code gehen. Für einen Scannerbefund dessen eigenen Bericht heranziehen. [Sicherheitsbefunde einordnen](../assurance/security.md) |
| **Cyber Resilience Act (CRA)** – Welche technischen Belege gibt es beispielsweise für Sicherheitstests oder Aktualisierungen? | Die mitgelieferte Zuordnung verweist auf vorhandene Kontrollen und Nachweisarten. Ein Verbraucher kann einen vorhandenen Nachweis für einen benannten Geltungsbereich mit einer bestimmten Mappingfassung verbinden. | Revision, Evidence und Geltungsbereich nachlesen. Das CRA-Mapping ist informativ und löst selbst weder einen Sicherheitstest noch eine Freigabe aus. [Framework-Zuordnungen](../assurance/quellen/compliance-framework-mappings.md) |

Diese Funktionen liefern technische Nachweise und Zuordnungen, aber keine automatische Zertifizierung oder rechtliche Konformitätsbestätigung.

[Audit-Trail](../reference/quellen/readme-technical.md#14-audit-trail) · [Security und Compliance](../development/quellen/technical-overview.md#security-technische-compliancehilfen-und-erweiterung)

## Eine Entscheidung später untersuchen

Ein Testergebnis für den früheren Head eines Pull Requests beantwortet keine Prüffrage über nachträglich geänderten Code. Für die Zuordnung vergleicht der Core neben der Revision auch den genehmigten Vertrag und die wirksamen Prüfregeln.

Vom PR über den geprüften Commit zum Kandidaten und Vertrag zurückgehen. Für eine manuelle Abnahme den zulässigen Akteur und das konkrete Kriterium feststellen. Ein Ereignis über den versuchten Push genügt erst zusammen mit dem nachgelesenen SCM-Ergebnis, um den erreichten Stand zu belegen.

## Anwendung und Referenz

[Eine Nachweiskette prüfen](../assurance/evidence.md) · [Funktionsübersicht](features.md)

[Technisch vertiefen · Auftrag und Laufzeitdaten technisch zuordnen](../development/integrations.md#scm-bedienoberflächen-und-laufzeitdaten)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#auditspur-herkunft-und-integrität) |
