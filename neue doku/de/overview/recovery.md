# Reparatur, Neuplanung und Wiederanlauf

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Reparatur, Neuplanung und Wiederanlauf**
<!-- /Pfadanzeige -->

Ein Auftrag ist stehen geblieben. Ob das Team den Code korrigieren, einen neuen Plan schreiben oder einen unterbrochenen Schritt fortsetzen sollte, hängt davon ab, **wo** er stehen blieb. Im Issue steht das vereinbarte Ziel, im Dashboard der letzte bearbeitete Schritt. Im Git-Repository sieht das Team, welcher Code bereits angekommen ist.

Für den nächsten Schritt ist entscheidend, **was bereits Wirkung hatte**. Ist nur ein geeignetes Kriterium fehlgeschlagen, kann eine Korrektur am Kandidaten genügen. Hat sich das Ziel geändert, braucht es eine neue Planung. Ging nach einer SCM-Aktion die Verbindung verloren, muss das Team zuerst feststellen, ob der Pull Request oder die Änderung dort bereits existiert.

## Funktionsweise

### Healing

Meldet Gate 11 für den geprüften Commit einen geeigneten Kriterienfehler, kann der Worker genau einmal versuchen, den Code zu reparieren. Anschließend durchläuft der neue Kandidat erneut die Gates.

### Replan

Replan erstellt einen neuen Plan, wenn die Anforderungen oder der bisherige Lösungsweg geändert werden müssen. Der Ersatzplan benötigt in allen Profilen eine neue menschliche Freigabe.

### Resume

Resume kann unterstützte unterbrochene Abschlussschritte nach erneuter Prüfung des Zustands fortsetzen. Eine unterbrochene Modellantwort wird dadurch nicht rekonstruiert.

## Wiederanlauf und Sicherung

Für schwerere Betriebsunterbrechungen existieren eigene Diagnose-, Backup-, Restore- und Abgleichverfahren.

Vor einer Fortsetzung vergleicht der Betreiber den gespeicherten Abschlussschritt mit Arbeitsbereich und SCM. Das verhindert etwa, dass ein bereits sichtbarer Push ungeprüft wiederholt wird. Unklare Arbeitsbereiche lassen sich inspizieren und in Quarantäne nehmen. Eine Sicherung des Laufzeitstands umfasst weder Git-Arbeitsbereiche noch Auditprotokoll und Schlüssel. Sie benötigen eigene Sicherungen. Diese sind von der normalen Workflow-Reparatur zu unterscheiden.

[Wiederanlauf und Bedienung](../operations/quellen/dashboard.md#versuch-beenden-neu-planen-oder-technisch-fortsetzen-920) · [State und Wiederherstellung](../operations/quellen/state-store.md)

## Hotfix nach einer Betriebsunterbrechung

Illustratives Beispiel: Ein Team korrigiert das Einlesen einer Lieferdatei. Während der Übergabe fällt der Dienst aus. Der Operator prüft zunächst, ob der Commit im SCM schon sichtbar ist. Passt der gespeicherte Abschlussschritt, kann die Finalisierung fortgesetzt werden. Verlangt der Fachbereich inzwischen ein anderes Dateiformat, braucht der Auftrag einen neuen Plan.

## Anwendung und Referenz

[Den passenden Wiederanlauf wählen](../workflows/recovery.md) · [Funktionsübersicht](features.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#reparatur-neuplanung-und-wiederanlauf) |
