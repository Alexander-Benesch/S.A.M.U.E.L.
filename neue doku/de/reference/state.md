# Zustände, Ereignisse und technische Verträge

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Zustände, Ereignisse und technische Verträge**
<!-- /Pfadanzeige -->

Für eine Diagnose zuerst den Produzenten eines Zustands bestimmen. Ein SCM-Label, ein Gate-Ergebnis, eine gespeicherte Operationsabsicht und eine Dashboardprojektion können zum selben Issue unterschiedliche Dinge aussagen.

SQLite ist eine dateibasierte Datenbank. S.A.M.U.E.L. legt sie beim Einrichten automatisch an. Sie speichert unter anderem, welcher Plan für welches Issue freigegeben wurde, welche Arbeitsschritte begonnen haben und welche Zustände nach einem Neustart noch geklärt werden müssen. Der Issue-Text und die Kommentare liegen im Repository-Dienst. Für die Standardeinrichtung liegt die Hauptdatei auf dem Dockerhost unter `/var/lib/samuel/samuel-state.sqlite3`, im Container unter `/app/data/samuel-state.sqlite3`. Nativ bestimmt `data_dir` den Ort.

Beispiel: Nach der Freigabe von Issue 42 bindet S.A.M.U.E.L. den Versuch an den freigegebenen Plan. Nach einem Neustart prüft es die gespeicherte Bindung, den aktuellen Repositoryzustand und vorhandene Checkpoints. Bei fehlendem oder inkonsistentem Nachweis bleibt die entsprechende Aktion gesperrt. Mit `samuel state status --read-only --json` lässt sich der bestehende Zustand prüfen. Bei vollem Datenträger oder fehlendem Schreibrecht zuerst Platz bzw. Rechte am gemeldeten Pfad prüfen. Bei Beschädigung oder unvollständiger Wiederherstellung den vorhandenen Datenstand sichern und den dokumentierten Restore- und Reconcile-Weg verwenden. Das Kopieren allein der geöffneten Hauptdatei erfasst ausstehende WAL-Daten nicht zuverlässig.

## Bezeichner richtig lesen

| Ebene | Beispiele | Bedeutung und Quelle |
| --- | --- | --- |
| Planung | `status:plan`, `status:approved` | SCM-Projektion und an den aktiven Plan gebundene Zulassung getrennt lesen. |
| Ausführung | `CodeGenerated`, `PRCreated` | Ein erzeugter Kandidat kann erst nach der gebundenen Prüfung zu einem bestätigten PR führen. |
| Kriterien | `passed`, `failed`, `error`, `manual_pending`, `missing_evidence`, `not_applicable` | Jeder Befund gehört zu Kriterium und Prüfgegenstand. |
| Vorlauf und Stages | `skipped_precondition`, `not_attempted` | Der nachgelagerte Schritt wurde übersprungen bzw. noch nicht ausgeführt. |
| Abschluss | `merged`, `PRMerged` | Bei der Prüfung die erreichte SCM-Wirkung und die Merge-SHA nachlesen. |
| Wiederanlauf | Checkpoint und Intent | Der Checkpoint bezeichnet eine gesicherte Grenze, der Intent eine vorbereitete Wirkung. Der Remotezustand entscheidet mit über die Fortsetzung. |

[Runtime-Übergänge und Inventar](quellen/runtime-reference.md) · [Dashboardzustände und Fehlergründe](../operations/quellen/dashboard.md) · [Vollständiger Ereignis- und Command-Katalog](quellen/readme-technical.md#4-events-104-und-commands-20)

## Datenmodelle und Schemas

- **Plan und Prüfgegenstand:** Der Acceptance Contract enthält erlaubte Pfade und typisierte Kriterien. Das EvaluationSubject bindet Repository, vollen Ausgangs- und Zielcommit, Vertrag und Prüfregeln. Implementierter Prüfgegenstand (`samuel/core/evaluation_subject.py`) · [Kriterienvertrag](quellen/readme-technical.md#10-akzeptanzkriterien-verifier)
- **Laufzeitstand:** SQLite hält unter anderem gebundene Freigaben, Claims, Checkpoints, Budgetversuche, Operationsabsichten, Beobachtungen, Identitäten und redigierte Runprojektionen. [Tabellen und exakte SQL-Struktur](../operations/quellen/state-store.md#exakte-sql-struktur)
- **Arbeitsbereiche:** Die Registry für Run- und Verifikations-Worktrees besitzt eine eigene Datenbank und Sicherungsgrenze. [Workspace-Schema](../operations/quellen/state-store.md#zweite-datenbank-workspace-registry)
- **Ereignisse und Audit:** Busereignisse tragen Kontext und Korrelation. Die lokale Auditspur kann mit einer HMAC-Kette gesichert sein. Git-Trailer, Filter und Audit-Schlüssel haben unterschiedliche Aufgaben. [Auditvertrag](quellen/readme-technical.md#14-audit-trail)
- **Erweiterungen:** Der öffentliche JSON-Vertrag beschreibt Manifest, Request und Resultat einschließlich Versionen und Digests. [Felder und JSON-Schemas](../development/quellen/extension-contract.md) · [Extension-Datenvertrag](../development/quellen/extension-contract.md)

## SCM-, Prüf- und Betriebsereignisse zuordnen

Die folgenden Typen ergänzen das Ereignisverzeichnis. In einem konkreten Audit zählt das tatsächlich protokollierte Ereignis. Die Definition eines Typs belegt noch keine Zustellung.

| Ereignistypen im Code | Bedeutung für die Auswertung |
| --- | --- |
| `IssueOpened` (`samuel/core/events.py:310`), `IssueClosed` (`samuel/core/events.py:315`), `PullRequestOpened` (`samuel/core/events.py:325`), `PullRequestClosed` (`samuel/core/events.py:335`) | SCM-Aktivität zu einem Issue oder Pull Request. Akteur, Zeitpunkt und Herkunft helfen bei der Zuordnung. Die Beobachtung erteilt keine Workflowfreigabe. |
| `ScopeCreepDetected` (`samuel/core/events.py:388`) | Der Plan greift über den beschriebenen Auftrag hinaus. Der Planer berücksichtigt den Scope-Schalter, wenn er über eine Blockade entscheidet. |
| `OutOfScopeDiff` (`samuel/core/events.py:421`) | Der tatsächliche Diff berührt zusätzliche Dateien. Der Befund und die verbindliche Scopeprüfung für den Kandidaten sind getrennt zu beurteilen. |
| `TamperDetected` (`samuel/core/events.py:522`), `UnauthorizedChange` (`samuel/core/events.py:534`), `IntegrityViolation` (`samuel/core/events.py:542`) | Die Typen unterscheiden Manipulationsverdacht, eine unautorisierte Änderung und eine fehlgeschlagene Integritätsprüfung. Die Ursache ergibt sich aus Ereignisquelle und Befund. |
| `ConfigChanged` (`samuel/core/events.py:551`) | Eine Bedienhandlung hat Konfiguration geändert. Einstellung und Herkunft mit dem betroffenen Laufzeitstand vergleichen. |
| `LockfileChanged` (`samuel/core/events.py:607`), `UnresolvedSymbol` (`samuel/core/events.py:616`) | Eine Lockfile-Änderung betrifft den Abhängigkeitssatz. Ein unaufgelöstes Importsymbol bleibt ein eigener Analysehinweis. |
| `QualityCheckCompleted` (`samuel/core/events.py:627`) | Anbieter, Modell und Aufgabe lassen sich den gemeldeten Qualitätsdaten eines Laufs zuordnen. Ein einzelner Score gibt kein Modell für spätere Aufträge frei. |

## Nach einem Neustart

Für Befund und Handlung getrennte Aufrufe verwenden. `samuel state dump --read-only --json` liefert eine begrenzte Diagnose. Der ausführbare Wiederanlauf prüft Bindungen und mögliche externe Wirkungen erneut. [Betriebsverfahren](../operations/restore.md) · [Kommandoübersicht](cli.md) · [Nachrichten- und Feldreferenz](contracts.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#zustände-ereignisse-und-technische-verträge) |
