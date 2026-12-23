# Tests, Gitea-Runner und Proxmox-Testumgebung

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Wie S.A.M.U.E.L. entwickelt wird](index.md) → **Tests, Gitea-Runner und Proxmox-Testumgebung**
<!-- /Pfadanzeige -->

Für eine Änderung am Produkt gibt es drei verschiedene Prüfgegenstände. Lokal prüft das Team den Quellcheckout. Gitea Actions prüft den für einen Pull Request oder Tag ausgecheckten Stand in einer definierten Umgebung. Eine Installations- oder Golden-Prüfung verwendet einen gesonderten Zielgast und das dafür übergebene Release. Ein grüner CI-Lauf beantwortet deshalb noch keine Frage über eine frische Installation.

## Welche Tests laufen am Beitrag?

Beim Lesen eines Testergebnisses zuerst auf die Herkunft achten. Der lokale Test beschreibt den Arbeitsstand des Entwicklers. Beim Ergebnis am Pull Request zählen der von Gitea ausgecheckte Commit und der Job, der darauf lief. Geht es um die erste Anmeldung nach einer Installation, muss zusätzlich das installierte Release auf dem Zielgast bekannt sein.

In der eingerichteten Entwicklungsumgebung lassen sich zuerst die zum Fehler passenden Regressionstests ausführen. Für einen Befundexport etwa prüft `.venv/bin/python -m pytest -q samuel/adapters/audit/tests/test_sarif.py` Auswahl, Inhalt und Dateiausgabe. Für einen Self-Mode-Beitrag ist `.venv/bin/python -m pytest -q tests/test_self_mode.py` ein gezielter Einstieg. Den breiten Lauf über beide Testbäume startet `.venv/bin/python -m pytest tests/ samuel/`. [Entwicklungsumgebung und weitere Prüfkommandos](../development/contributing.md)

Der Workflow in `.gitea/workflows/ci.yml` prüft Pull Requests gegen `main` und Änderungen auf `main`. Jeder Job zeigt, welchen Teil des Beitrags er geprüft hat.

| Anzeige in Actions | Bedeutung |
|---|---|
| `preflight` | Prüft Quellbindungen, Wiki, Ruff, Formatierung und die mit `ci_preflight` markierten Regressionen auf Python 3.12.14. Ein Fehler stoppt den Lauf vor beiden langen Testsuiten. |
| `python-compatibility` | Python 3.12.14 prüft die übrigen Fälle. Python 3.14.7 prüft alle Fälle. Damit wird jeder Test auf jeder Version einmal ausgeführt. pytest stoppt beim ersten Fehler. |
| `lint-and-test` | Dieser Pflichtjob startet nach beiden erfolgreichen Python-Läufen. Er prüft unter anderem Paketbau, Lizenz, Typen und Abhängigkeiten sowie gezielt den GitHub-Adapter und das Audit-Werkzeug. |
| `release-gate` | Läuft zusätzlich bei einem Versionstag. Bei einem Pull Request ist „übersprungen“ der erwartete Status. |

Zur Fehlersuche in Actions den Lauf zum aktuellen PR-Commit öffnen und den ersten fehlgeschlagenen Schritt lesen. Wartet ein Job auf einen freien Runner, hat er noch keine Startzeit. Nach der Übernahme lässt sich die Wartezeit von der Einreihung bis zum Start ablesen. Ein abhängiger Job wartet zuerst auf seine Vorgänger. Bei einem langen Testlauf zeigen die Schrittdauer und am Ende die Liste der zehn langsamsten Tests, wo die Zeit angefallen ist.

## Wer führt die Gitea-Jobs aus?

Der dedizierte Runner übernimmt Jobs mit dem Label `public-runner-example`. Der dokumentierte Infrastrukturstand bindet Gitea 1.27.2, Gitea Runner 3.3.1 und das Linux-amd64-Jobimage. Das Label dient der Zuteilung. Welche Werkzeuge tatsächlich im Job verfügbar sind, bestimmt das über seine Image-ID gebundene Containerimage. `tools/build_ci_runner_image.sh` beschreibt seinen Aufbau. Checkout und Python-Setup sind im Workflow an Action-Commits gebunden.

Bleibt ein Lauf in der Warteschlange, in Gitea zunächst die angeforderte Kennzeichnung, den Registrierungsstatus des Runners und einen bereits laufenden Job prüfen. Der dokumentierte Runner verarbeitet mit `capacity: 1` einen Job gleichzeitig. Beginnt der Job und scheitert im Python-Setup, den im Jobimage vorinstallierten Interpreter für die angeforderte Matrixversion prüfen. Den Jobstatus immer gemeinsam mit dem zugehörigen Workflowlauf lesen. [CI-Ergebnis dem Änderungsstand zuordnen](../operations/quellen/ci-runner-operations.md#einen-ci-status-zuordnen)

## Nimmt der Runner neue Jobs an?

Ein Pull Request kann auf Pflicht-CI warten, obwohl der Runnerprozess läuft. Für den dokumentierten internen Gitea-Runner lässt sich der Unterschied direkt am Runnerhost feststellen.

1. In Gitea Actions den wartenden Job öffnen und das geforderte Label mit der Runnerregistrierung vergleichen.
2. Am Runnerhost `curl -i http://127.0.0.1:9101/healthz` und `curl -i http://127.0.0.1:9101/readyz` ausführen. Die erste Abfrage betrifft den Prozess, die zweite die Annahme neuer Jobs. Bei ausgesetzter Annahme den Gitea-Healthcheck des Runners und den freien Platz im Workspace prüfen. Unter 1024 MiB freiem Platz pausiert die Annahme. Bereits laufende Jobs laufen weiter.
3. **Vor einem geplanten Stopp** in Gitea den Status der zugeteilten Jobs prüfen. Lokal mit `curl -fsS http://127.0.0.1:9101/metrics | grep '^gitea_runner_job_running'` kontrollieren, dass die Metrik den Wert 0 meldet. Eine fehlende Metrik ist kein Nullwert. Bei laufender Arbeit den Abschluss abwarten und beide Anzeigen erneut prüfen.
4. Erst dann als zuständiger Betreiber `sudo systemctl stop act_runner.service` ausführen. Nach der Wartung mit `sudo systemctl start act_runner.service` starten und die beiden Endpunkte erneut abfragen. Den nächsten passenden Job in Gitea bis zur Zuteilung verfolgen.

Diese Endpunkte gehören zum separaten CI-Runner. Ob S.A.M.U.E.L. selbst für einen Auftrag bereit ist, zeigt dessen [Betriebsdiagnose](../operations/diagnostics.md).

## Welches Image gehört zum Installationstest?

Das **CI-Jobimage** liefert die Werkzeuge für die Repositorytests. Der **Proxmox-Testgast** stellt einen definierten Ausgangszustand für die Installation bereit. Das **Produktimage** gehört zum übergebenen Release-Kit. Die drei haben unterschiedliche Identitäten. Ein unverändertes Jobimage sagt beispielsweise nichts über den Inhalt eines Testgasts nach einem früheren Lauf aus.

Für den in Entwicklungsauftrag #658 dokumentierten Test wurde ein eigener unprivilegierter Proxmox-LXC mit Debian 13.6 und einem Basissnapshot namens `clean-base` verwendet. Das ist ein belegter Ausgangszustand dieses Versuchs. Eine heute allgemein verbindliche Template-ID oder ein dauerhaft gültiger Proxmox-Image-Digest ist im Produktrepository nicht ausgewiesen.

Der spätere Installationsauftrag #1090 dokumentiert außerdem frische VM-Versuche und die Aufbewahrung eines versuchsgebundenen QCOW2-Datenträgers bei einer Unterbrechung. Ein solches Abbild hält den Zustand des betreffenden Versuchs fest. Für eine Wiederholung muss wieder angegeben werden, von welcher Ausgangsbasis der neue Gast gestartet wurde.

Für einen neuen Installationsversuch im Prüfprotokoll Gasttyp, Basisimage beziehungsweise Snapshot, Releaseversion und Artefakt-Digest getrennt erfassen. Festhalten, ob der Versuch mit einer frischen Basis oder mit einem vorhandenen Installationsstand begann. Anschließend Projektbindung, Konfiguration und tatsächlichen Lauf dem verwendeten Versuch zuordnen. So bleiben eine Erstinstallation, ein Update und eine Wiederholung unterscheidbar. [Golden-Probe und formale Abnahme](golden-tests.md) · [Übergabe des Releasekandidaten](release.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#tests-gitea-runner-und-proxmox-testumgebung) |
