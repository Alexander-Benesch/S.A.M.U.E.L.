# Technische Verträge und Feldreferenzen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Technische Verträge und Feldreferenzen**
<!-- /Pfadanzeige -->

Der technische Bezeichner und der tatsächliche Consumer bestimmen, welche Referenz gilt. Die folgenden Einstiege führen zu den vollständigen Listen und Feldern im Produktbestand. Für die Bedienung eines konkreten Auftrags sind die Werte der laufenden Installation maßgeblich.

## Nachrichten, Komponenten und Daten

| Gesucht | Maßgebliche Detailreferenz | Verwendung |
| --- | --- | --- |
| Command | [Command-Typen und Verbraucher](quellen/readme-technical.md#commands-imperative-typdefinitionen) | Typ und Empfänger eines angeforderten Vorgangs zuordnen. |
| Event | [Ereignistypen](quellen/readme-technical.md#events-pubsub-fan-out) und [ergänzende SCM-, Prüf- und Betriebsereignisse](state.md#scm--prüf--und-betriebsereignisse-zuordnen) | Ein eingetretenes Ereignis und seine Verarbeitung untersuchen. |
| Übergang | [Ausgelieferte Profile](quellen/readme-technical.md#vordefinierte-workflows) · [Laufzeitübergänge](quellen/runtime-reference.md#workflowübergänge) | Feststellen, ob ein Ereignis im Profil einen weiteren Command auslöst. |
| Port und Adapter | [Ports im Detail](quellen/readme-technical.md#ports-im-detail) · [Adaptergruppen](quellen/readme-technical.md#7-adapter-katalog) | Abstraktion, Implementierung und Registrierung unterscheiden. |
| SQLite-Struktur | [Tabellen, Spalten und Constraints](../operations/quellen/state-store.md#exakte-sql-struktur) | Laufzeitdaten und ihre Beziehungen anhand des Schemas nachvollziehen. |
| Öffentlicher Extensionvertrag | [Formate und öffentliche Artefakte](../development/quellen/extension-contract.md#öffentliche-artefakte) · [Eingangs- und Datengrenzen](../development/quellen/extension-contract.md#eingangs--und-datengrenzen) | Ein fremdes Resultat an den konkreten Request binden und verifizieren. |

Für eigene Produktadapter definieren die [Adapterverträge](adapter-ports.md) die Methoden, Eingaben und Ergebnisse. Die praktischen Anleitungen zeigen die Registrierung und Prüfung für [Modellanbieter](../development/extensions.md#einen-modellanbieter-einbinden), [Prüfadapter](../development/extensions.md#einen-prüfadapter-ergänzen) und [Sprachanalyse](../development/extensions.md#eine-sprache-für-den-codekontext-ergänzen).

## Bedienverträge und Konfiguration

| Technisches Detail | Verbindliche Auflösung |
| --- | --- |
| Unterbefehl, Parameter, Voraussetzungen und Exitverhalten | [Argumente, Voraussetzungen und Ergebnisgrenzen](quellen/readme-technical.md#argumente-voraussetzungen-und-ergebnisgrenzen) · [Watch-Exitvertrag](quellen/readme-technical.md#watch-exitvertrag) |
| HTTP-Status, Fehlerobjekt, Identität und Sitzungen | [HTTP-Antworten richtig lesen](quellen/readme-technical.md#http-antworten-richtig-lesen) · [Auth- und Identityfelder](quellen/readme-technical.md#auth--und-identityfelder) |
| Settings, aktive Proben, gespeicherte Werte | [Konfiguration, Prompts und aktive Proben](quellen/readme-technical.md#konfiguration-prompts-und-aktive-proben) · [19. Konfigurations-Dateien](quellen/readme-technical.md#19-konfigurations-dateien) |
| Daten einer Workflowprojektion oder eines Issue-Commands | [Lesende Projektionen und Workflowcommands](quellen/readme-technical.md#lesende-projektionen-und-workflowcommands) |
| Modell-, Prompt- und Taskprioritäten | [Konfigurationsauflösung](../operations/quellen/agent-configuration-reference.md) · [Promptauflösung](../operations/quellen/agent-prompts-and-instructions.md) |
| Kriteriengrammatik, Runner und Gatepolicies | [AC-Typen](quellen/readme-technical.md#ac-typen) · [Test-Runner-Auto-Detection](quellen/readme-technical.md#test-runner-auto-detection) · [Registrierte Tags und Profile](quellen/runtime-reference.md) |
| Commitbindung und Review | [Review und erwarteter Head](quellen/readme-technical.md#review-und-erwarteter-head) · Prüfgegenstand im Code (`samuel/core/evaluation_subject.py`) |

## Beispiel einer Nachschlagefrage

Ein Operator sieht nach dem Versuch einer Freigabe weiterhin einen wartenden Workflow. Zuerst die [auftragsbezogene Entscheidung](../workflows/plan-approval.md) prüfen. Für einen API-Consumer anschließend in der [Routenliste](api.md) die lesende Diagnose vom schreibenden Eingriff unterscheiden. Die Feldreferenz benennt die zugehörige Zugriffsvoraussetzung. Ein erfolgreiches HTTP-Lesen bestätigt allein, dass die Projektion abrufbar war. [Status und Projektionen](state.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#technische-verträge-und-feldreferenzen) |
