# Einrichten und betreiben

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Einrichten und betreiben**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](debug.md) · [SAM-, G- und F-Kennungen](../reference/diagnosecodes.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Der Betreiber sorgt dafür, dass S.A.M.U.E.L. am richtigen Projekt arbeiten kann. Dazu gehören das Repository mit seinen Issues, die Arbeitskopie auf dem Rechner, die Zugänge zu den Sprachmodellen und die Personen, die im Dashboard handeln dürfen. Für die erste Installation führt der Weg vom [Installationspaket bis zum ersten Auftrag](../getting-started/index.md). Dieser Bereich begleitet die Arbeit an einer bereits eingerichteten oder laufenden Instanz.

## Zugang und Betrieb einrichten

**Ein neues Team übernimmt das Projekt.** Zuerst im [Dashboard die Konten und Rollen prüfen](dashboard.md). Anschließend [Repository, Botrechte und Arbeitskopie vergleichen](project.md). Der Bot muss zum Beispiel Kommentare in genau dem Repository schreiben dürfen, in dem das Team seine Issues anlegt.

**Das Team möchte mit einem anderen Modell arbeiten.** In der [Modellkonfiguration](configuration.md) auswählen, ob die Änderung die Planung, die Codebearbeitung oder eine andere Aufgabe betrifft. Die Vorschau zeigt die wirksame Anweisung. Die Änderung wird erst mit der Übernahme für den Betrieb wirksam.

**Ein Auftrag kommt nicht weiter.** In der [Fehlerdiagnose](diagnostics.md) beim letzten abgeschlossenen Schritt beginnen. Ein wartender Plan braucht die Entscheidung einer Person. Bei einem technischen Fehler hilft der Befund zum betroffenen Zugang oder Arbeitsschritt.

**Eine neue Version oder ein Restore steht an.** Vor einem [Versionswechsel](maintenance.md) die laufende Installation und das zulässige Ziel feststellen. Die [Wiederherstellung](restore.md) erklärt, welche Daten getrennt gesichert werden und wie sich nach dem Zurückspielen feststellen lässt, ob ein Git-Schritt bereits ausgeführt wurde.

Für laufende Installationen sind außerdem die [Aufbewahrung von Daten und Herkunftsangaben](privacy.md) und die [wirksamen Funktionsschalter](feature-flags.md) relevant.

## Betriebsaufgaben direkt öffnen

| Aufgabe | Bedienweg |
| --- | --- |
| Modell je Aufgabe wählen, Ersatzrouten und Zeitfenster einrichten | [LLM-Routing und Tag-/Nachtbetrieb](modellbetrieb.md) |
| OpenRouter-Preise und Benchmarks aktualisieren, fehlende Daten untersuchen | [Modellkatalog und Qualitätshinweise](modellbetrieb.md#openrouter-katalog-und-benchmarks-aktualisieren) |
| Self-Aufträge und den zurückgestellten Einsatz einordnen | [Self-Mode am Produktrepository betreiben](self-betrieb.md) |
| Watch, Nachtprofil und zulässigen Automatisierungsgrad wählen | [Auftragsauswahl und Workflowprofile](../overview/profiles.md) |
| Promptvarianten, Antwortlimits und Auftragsbudget wirksam ändern | [Konfigurationssitzung öffnen und übernehmen](configuration.md#änderungen-im-laufenden-betrieb-übernehmen) |
| Testumgebung prüfen und Ursachen blockierter Aufträge unterscheiden | [Python und pytest für das Zielprojekt](pytest-toolchain.md) · [Fehlerdiagnose](diagnostics.md) |
| Benachrichtigungen, fehlgeschlagene Zustellungen und Labelabgleich prüfen | [Empfänger konfigurieren](configuration.md#andere-konfigurationsbereiche) · [Feature Flags, Labels und DLQ](quellen/dashboard.md#feature-flags-labels-und-dlq) |
| Externe Dokumentationserweiterung einrichten | [Status und Einstellungen im Dashboard](quellen/dashboard.md#documentation-extension) |
| Zugriffe, Audit und Datenaufbewahrung prüfen | [Benutzer und Dashboardrollen](dashboard.md) · [Datenschutz und Aufbewahrung](privacy.md) · [Auditnachweise](../assurance/evidence.md) |

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#einrichten-und-betreiben) |
