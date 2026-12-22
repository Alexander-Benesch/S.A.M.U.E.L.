# Zugangsdaten, Attribution und Aufbewahrung betreiben

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Zugangsdaten, Attribution und Aufbewahrung betreiben**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](debug.md)

Für die Prüfung einer Installation sind drei Fragen getrennt zu beantworten. Welche Daten gelangen zum Modell? Welche Beteiligung wird sichtbar? Welche lokalen Bestände dürfen aufbewahrt, verändert oder gelöscht werden?

## Daten vor der Übergabe schützen

Bei einem Auftrag können Inhalte des Issues und ausgewählte Ausschnitte aus dem Projektcode in eine Modellanfrage eingehen. Wer einen externen Anbieter einrichtet, muss deshalb zuerst wissen, welche Inhalte das Projekt für diesen Dienst freigibt. Davon getrennt ist die spätere Frage, welche lokale Spur über die Modellbeteiligung erhalten bleiben soll.

Die Runtime bezieht die eingerichteten Zugangsdaten über den Secrets-Adapter. Für Git über HTTP begrenzt der Askpass-Helfer die Weitergabe auf die vorgesehene Repositoryoperation. Die Identität für eine Releaseveröffentlichung gehört in einen getrennten Betriebskontext. Die konfigurierten PII-Filter können bekannte Muster vor der Modellübermittlung ersetzen. Unter *Security* und *Compliance* Providerstandorte, Transferhinweise und die zuständige Betreiberbewertung prüfen. [Secrets und Berechtigungsgrenzen](../assurance/quellen/security.md) · [Datenschutz und Verarbeitung](../assurance/quellen/dsgvo-vvt.md)

## Attribution und Risikoklasse ändern

Im Setup als berechtigter Betreiber in *Compliance* die Herkunft der Risikoklasse prüfen. Ein gesetztes `SAMUEL_RISK_CLASS` bindet den Wert aus der Umgebung. Andernfalls kann die vorgesehene Auswahl gespeichert werden. Mit der Kennzeichnung externer Modellbeteiligung und deren Ausführlichkeit getrennt umgehen. Bei `high_risk` ist eine entsprechende Attributionsänderung gesperrt.

Bei `configuration_partial_persistence` wurden die Änderungen nur teilweise gespeichert. Flag und Privacywert prüfen, dann den für den Stand dokumentierten Wiederanlauf durchführen und die wirksamen Consumer vergleichen. Eine Git-Attribution benennt die beteiligte Modellquelle. Die Commit-Signatur und eine integritätsgesicherte Auditspur erfordern ihre eigenen Nachweise. [Bedienfelder und Sperren](quellen/dashboard.md#compliance-und-attribution-bedienen)

## Aufbewahrung und erneute Ableitung

Mit `samuel retention dry-run --json` die lokalen Kategorien und die geplante Behandlung lesen. Ausgeliefert sind die Kategorien berichtend und der globale Stopp ist aktiv. Es gibt keinen automatischen Zeitplan. Eine spätere wirksame Ausführung verlangt unter anderem Kategorie, gebundenen Plan, Stichtag und die erforderlichen Betreiberentscheidungen. Ein verwaltetes SQLite-Backup hat eine eigene Grenze. [Sicherung und Restore](restore.md)

`samuel retention replay-scores --issue NUMMER --json` kann abgeleitete Bewertungen anhand der gespeicherten Beobachtungen erneut bilden. Eine solche Berechnung wiederholt weder den externen Modellaufruf noch die menschliche Freigabe. Für die Anonymisierung lokaler JSONL-Logs existiert ein gesonderter Handler. Ein allgemeiner Bedienweg dafür ist nicht belegt. Änderungen an signierten Auditdaten unterbrechen die ursprüngliche Integritätsprüfung. [CLI und Autoritätsbedingungen](../reference/cli.md) · [Audit und Herkunft](../assurance/evidence.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#zugangsdaten-attribution-und-aufbewahrung-betreiben) |
