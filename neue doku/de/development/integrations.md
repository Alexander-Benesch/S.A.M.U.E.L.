# SCM, externe Prüfer und Ausführung anbinden

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **SCM, externe Prüfer und Ausführung anbinden**
<!-- /Pfadanzeige -->

Vor der Auswahl des Anschlusses festlegen, welches Ergebnis benötigt wird. Für einen vorliegenden Commit, einen bereits beendeten CI-Lauf und einen gezielt beauftragten Prüfer gibt es verschiedene Eingänge.

## Den passenden Eingang wählen

| Ausgangslage | Übergabe und Ergebnis | Reichweite |
| --- | --- | --- |
| Das Team liefert bereits bearbeiteten Code | Einen passiven Git-Kandidaten für das bekannte Repository und den exakten Stand vorlegen. Der vorhandene Prüfpfad bewertet die gebundenen Daten. | Keine allgemeine Steuerung des Produzenten oder automatische Erzeugung eines PR. |
| Ein Gitea-Actions-Lauf ist abgeschlossen | Der lesende Adapter kann Repository, Commit, Lauf und Jobstatus erfassen. `samuel evidence assess` ordnet die Beobachtung nach den geltenden Regeln ein. | Die Auswertung kann als in-toto-förmiges Statement dargestellt werden. Das Format allein bestätigt weder eine Signaturkette noch ein SLSA-Niveau. Der Leser startet keinen Scanner und übernimmt keine einzelnen Schwachstellenbefunde aus einem grünen Job. |
| Ein externer Dienst soll ein Kriterium prüfen | Der gesonderte Anschluss bindet Prüfauftrag und Antwort an den vorgesehenen Prüfgegenstand und die vertrauenswürdige Umgebung. | Deaktiviert ausgeliefert und betrieblich nicht qualifiziert. Die vorhandene Schnittstelle allein trägt keinen Pflichtnachweis. |
| Das Projekt führt seine eigenen Tests aus | Für vereinbarte Tests Runner, Selektor, Toolchain und Kriterienausgabe prüfen. Für fremde Berichte die tatsächlich verfügbaren SCM-Fakten separat zuordnen. | Ein lesbarer Bericht oder Containerstart belegt weder die fachliche Erfüllung aller Kriterien noch eine qualifizierte Sandbox-Isolation. |

### Einen extern erstellten Kandidaten prüfen

Für ein konkretes Issue mit gültigem, menschlich freigegebenem Plan den vollständigen Git-Head des Kandidaten ermitteln. Mit `samuel candidate submit ISSUE --head VOLLSTÄNDIGER_SHA --json` einreichen. Issue-Nummer und SHA durch die Werte des Auftrags ersetzen. Der statische Vorlauf prüft unter anderem den zulässigen Änderungsumfang. Passende vorhandene Evidence kann für genau diesen Gegenstand verwendet werden. Exit 0 bezeichnet den gebundenen passiven Erfolg, Exit 1 eine Ablehnung oder einen Fehler, Exit 2 die noch ausstehende Verifikation. Die Einreichung erstellt keinen PR. [Submit, Request und ihre Entscheidungsgrenzen](../reference/quellen/readme-technical.md#argumente-voraussetzungen-und-ergebnisgrenzen)

### Einen vorliegenden CI-Lauf auswerten

Für den Gitea-Actions-Leser den tatsächlich vorhandenen Lauf und eine Subjectdatei mit Repository, Basis, Head, Vertrags- und Policybindung bereitstellen. Das folgende Aufrufbeispiel ist illustrativ. Run-ID, Workflow und Ereignis müssen zum erwarteten Projektlauf passen.

```bash
samuel evidence assess --run-id 123 --attempt 1 --subject subject.json \
  --event pull_request --workflow .gitea/workflows/ci.yml --json
```

Den erwarteten Prüfkontext gibt die Installation vor. Der Leser gleicht ihn mit der Providerantwort ab. Eine erfolgreiche informative Zuordnung erzeugt eine persistierte Beobachtung mit Runbezug. Fehlende Daten, ein zu alter Lauf oder ein abweichender Head können die Zuordnung verhindern. [Subjectdatei und vollständiger Bedienweg](../getting-started/quellen/install.md#81-vorhandenen-gitea-check-advisory-bewerten)

### Warum lehnt der Gitea-Prüfprovider ein Ergebnis ab?

Bei einem beauftragten externen Test müssen Ergebnisdatei, Auftrag und Vertrauensprofil zusammenpassen. Das ausgelieferte Profil in `config/execution.json` ist deaktiviert und betrieblich noch nicht qualifiziert. Für die Untersuchung eines eingerichteten Profils sind unter `gitea` drei Grenzen wichtig.

| Feld | Vorgabe | Prüffrage |
| --- | ---: | --- |
| `max_artifact_bytes` | 262144 Byte | Bleiben das gemeldete Artefakt, der Download und die entpackte Evidence-Datei innerhalb der Größenbegrenzung? |
| `max_evidence_age_seconds` | 3600 s | Ist die zugesagte Gültigkeit von der Ausstellung (`issued_at`) bis zum Ablauf (`expires_at`) höchstens eine Stunde? |
| `clock_skew_seconds` | 60 s | Liegt die Ausstellung höchstens um die erlaubte Uhrabweichung in der Zukunft? |

Bei `gitea_evidence_freshness_invalid` zuerst die beiden UTC-Zeitstempel mit dem Profil und der Uhr des Prüfers vergleichen. Beispiel: Ein eben ausgestelltes Ergebnis mit zwei Stunden Gültigkeit überschreitet die ausgelieferte Grenze, obwohl es neu ist. Bei einem Größenfehler die vom Lauf gemeldete Größe und den Inhalt des gebundenen Artefakts untersuchen. Erst ein zur selben Anfrage gehörendes, gültiges Ergebnis kann im dafür qualifizierten Prüfweg berücksichtigt werden.

## SCM-Ereignisse und Berechtigungen

Für GitHub oder Gitea zuerst Repositoryziel, Zugang und erlaubte Aktionen bestimmen. Ein signiertes Webhook-Ereignis kann nach Prüfung der Identität, Aktion und konkreten Planfassung eine Entscheidung auslösen. Polling kann Zustände beobachten. Eine beobachtete Änderung eines Labels besitzt für sich allein keine Freigabebefugnis. Für PR und Merge müssen die Rechte des tatsächlich verwendeten Zugangs und der erwartete Head zum Vorgang passen. [Einrichtung am Projekt](../operations/project.md) · [Plan- und Kriterienfreigabe](../workflows/plan-approval.md)

## SCM, Bedienoberflächen und Laufzeitdaten

Für Änderungen an der Git-Anbindung den Port `IVersionControl` mit dem Gitea-Adapter (`samuel/adapters/gitea/adapter.py`) beziehungsweise dem GitHub-Adapter (`samuel/adapters/github/adapter.py`) vergleichen. Der Gitea-Adapter implementiert zusätzlich `ISCMCheckEvidenceReader`. Diese Fähigkeit ist separat nachzuweisen, wenn ein weiterer SCM-Adapter entstehen soll. Die Einbindung eines neuen Anbieters erfolgt als Produktbeitrag.

Für eine Bedienintegration zuerst die [CLI](../reference/cli.md) oder den zur Aufgabe passenden [HTTP-Endpunkt](../reference/api.md) wählen. Rolle, erwarteten Zustand und Rückgabe vor dem Test bestimmen. Bei einem Workflow die Korrelationskennung, den aktuellen Head und die beobachtete Entscheidung mit den [Zuständen und Ereignissen](../reference/state.md) vergleichen. Die [Dashboard-Erklärung](../overview/dashboard.md) und die [Auditspur](../overview/audit.md) zeigen, welche Informationen ein Betreiber oder Prüfer anschließend sehen kann.

## Ein Ergebnis für eine Entscheidung verwenden

Bei einer Bibliotheksmigration kann ein Scanner außerhalb des Produkts einen Bericht erzeugen. Zuerst festhalten, welcher Commit gescannt wurde. CI-Status, fachliche Einzelbefunde und menschliche Entscheidung sind drei verschiedene Ergebnisse. Für eine vorgesehene manuelle Abnahme die sichtbare Anweisung für Vertrag, Kriterium und Head verwenden. Bei abweichendem Head die Entscheidung für den aktuellen Stand neu prüfen.

[Integrationsprofil](quellen/technical-overview.md#welche-integration-heute-was-bedeutet) · Evidence-Vertrag im Core (`samuel/core/external_evidence.py`) · [CLI](../reference/cli.md) · [Sicherheit und Scanner](../assurance/security.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#scm-externe-prüfer-und-ausführung-anbinden) |
