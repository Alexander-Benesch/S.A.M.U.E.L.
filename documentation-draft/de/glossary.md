# Glossar

<!-- Pfadanzeige -->
[Startseite](index.md) → **Glossar**
<!-- /Pfadanzeige -->

Beim Lesen eines Auftrags begegnen ähnliche Begriffe an verschiedenen Stellen. Die **Planfreigabe** bezieht sich etwa auf den vorgeschlagenen Lösungsweg, die **manuelle Abnahme** auf ein vereinbartes Ergebnis am entstandenen Code. Die Einträge erklären solche Unterschiede. Ein Klick auf den Begriff führt zu der Seite, auf der er bei der Arbeit eine Rolle spielt.

[Dokumentationsstart](index.md) · [Funktionsindex](reference/functions.md)

## A bis D

| Begriff | Bedeutung |
| --- | --- |
| [Acceptance Contract](assurance/acceptance.md) | Vereinbarung im Plan über erlaubte Änderungen und Kriterien, an denen das Ergebnis geprüft wird. |
| [Akzeptanzkriterium](assurance/acceptance.md) | Eine konkret überprüfbare Anforderung. Ein Kriterium kann beispielsweise einen bestimmten Test oder die Entscheidung einer berechtigten Person verlangen. |
| [AST](overview/reference-worker.md) | Abstrakter Syntaxbaum. Eine strukturierte Darstellung von Quelltext, aus der der Worker etwa Python-Funktionen und ihre Zeilenbereiche ermittelt. |
| [Audit-Trail](assurance/evidence.md) | Aufgezeichnete Ereignisfolge zu einem Lauf. Eine Integritätsprüfung setzt die passende Sicherung und den ursprünglichen Schlüssel voraus. |
| [Authority](workflows/plan-approval.md) | Befugnis, eine konkrete Entscheidung für einen bestimmten Gegenstand zu treffen. Sichtbarkeit allein verleiht diese Befugnis nicht. |
| [Auto-Merge](overview/review-merge.md) | Optionale automatische Übernahme eines geprüften PR unter den geltenden Regeln und SCM-Voraussetzungen. |
| [Betriebsbereitschaft](operations/diagnostics.md) | Anzeige, welche Voraussetzungen für einen bestimmten Betriebsschritt geprüft und erfüllt wurden. |
| [Branchschutz](workflows/review.md) | Im SCM durchgesetzte Regeln für Änderungen am Zielbranch, etwa erforderliche CI-Prüfungen. |
| [Checkpoint](workflows/recovery.md) | Gesicherter Zwischenstand, an dem der Wiederanlauf die zulässige Fortsetzung prüfen kann. |
| [CI](development/integrations.md) | Continuous Integration. Die Projektpipeline führt ihre konfigurierten Jobs und Tests für einen Code-Stand aus. |
| [Claim](development/extensions.md) | Gebundener Anspruch oder Datensatz. Bei der Documentation Extension beschreibt ein Claim konkrete Dokumentbytes eines Commits. |
| [Client-Inventur](getting-started/install.md) | Erfassung bisheriger Browser, Skripte und Dienste vor dem Wechsel des Anmeldeverfahrens. |
| [Commit und Head](workflows/review.md) | Ein Commit bezeichnet einen bestimmten Git-Stand. Der Head eines Änderungskandidaten bezeichnet dessen aktuellen Spitzencommit. |
| [Control](assurance/controls.md) | Eine fachlich abgegrenzte Kontrolle mit Prüfgegenstand, Wirkung und Nachweisgrenze. |
| [Digest](reference/state.md) | Prüfwert über festgelegte Daten. Der Vergleich zeigt, ob die zugrunde gelegte Fassung übereinstimmt. |

## E bis P

| Begriff | Bedeutung |
| --- | --- |
| [Kandidatencommit](assurance/evidence.md) | Git-Stand, dessen Änderungen und Prüfergebnisse einer Entscheidung zugrunde liegen. |
| [EvaluationSubject](assurance/evidence.md) | Gebundener Prüfgegenstand aus Repository, Basis, Head und zugehörigen Vertrags- und Regelangaben. |
| [Evidence](assurance/evidence.md) | Nachweis mit Herkunft und Bezug zum Gegenstand. Seine Verwendung für eine Entscheidung hängt von den geltenden Regeln ab. |
| [Fallback](overview/llm-routing.md) | Konfigurierte Ersatzroute für einen Modellaufruf bei einem dafür geeigneten Fehler. |
| [Gate](assurance/gates.md) | Prüfschritt mit definierter Frage. Profil und Ergebnis bestimmen, ob der Ablauf fortgesetzt werden darf. |
| [Governance-Core](development/architecture.md) | Produktkern, der Regeln, Prüfgegenstände, Nachweise und Entscheidungen zusammenführt. |
| [Healing](workflows/recovery.md) | Begrenzter Reparaturversuch am Kandidaten nach einem dafür geeigneten Kriterienfehler. |
| [HMAC](assurance/evidence.md) | Schlüsselgebundener Prüfwert. Die verketteten Prüfwerte im gesicherten Auditlog lassen Veränderungen mit dem ursprünglichen Schlüssel erkennen. |
| [Intent](operations/restore.md) | Vor einer möglichen Außenwirkung gespeicherte Operationsabsicht. Ob die Operation wirksam wurde, muss am Ziel geprüft werden. |
| [LLM und Prompt](overview/llm-routing.md) | Ein Sprachmodell verarbeitet eine Anfrage. Der Prompt enthält Arbeitsanweisungen und den für die Aufgabe vorgesehenen Kontext. |
| [Mergecommit](workflows/review.md) | Commit, an dem in Git die Entwicklungslinien zusammengeführt werden. Im Pull Request lässt sich sein Stand mit dem zuvor geprüften Kandidaten vergleichen. |
| [Planfreigabe](workflows/plan-approval.md) | Autorisierte Zustimmung zum konkreten Plan vor der Codebearbeitung. |
| [Projektbindung](operations/project.md) | Festlegung von Repository und lokalem Checkout für eine Installation. Speichern und wirksames Aktivieren sind getrennte Schritte. |
| [Pull Request (PR)](workflows/review.md) | Vorschlag im SCM, Änderungen aus einem Branch in einen Zielbranch zu übernehmen. |

## R bis W

| Begriff | Bedeutung |
| --- | --- |
| [Recovery](operations/restore.md) | Betriebliche Wiederherstellung nach einem Fehler. Checkpoints, gesicherter Zustand und tatsächliche Außenwirkungen bestimmen das Vorgehen. |
| [Referenz-Worker](overview/reference-worker.md) | Mitgelieferte Implementierung zur modellgestützten Bearbeitung von Aufträgen und Code. |
| [Replan](workflows/recovery.md) | Begründete Neuplanung eines Auftrags mit eigener Planfassung und neuer Freigabe. |
| [Resume](workflows/recovery.md) | Kontrollierte technische Fortsetzung eines unterstützten, unterbrochenen Abschlussschritts. |
| [SARIF](assurance/security.md) | Austauschformat für Ergebnisse statischer Analysen. Der Produktexport erfasst die dafür unterstützten Befunde. |
| [SCM](operations/project.md) | Versionsverwaltungsplattform, hier Gitea oder GitHub. Sie verwaltet unter anderem Issues, Commits, PRs und Branchregeln. |
| [Scope](assurance/gates.md) | Der im Plan erlaubte Änderungsumfang, gegen den der tatsächliche Git-Diff geprüft wird. |
| [Self-Mode](overview/self-extensions.md) | Workflow für Vorschläge am eigenen Produktquellcode mit gesonderten Regeln und Betreiberentscheidung über die Installation. |
| [Skeleton](overview/reference-worker.md) | Kompakte strukturelle Übersicht eines Quelltextbestands, aus der relevante Ausschnitte für das Sprachmodell ausgewählt werden können. |
| [Tokenbudget](overview/llm-routing.md) | Kontingent für die Modellnutzung im Workflow. Ausgabegrenze eines einzelnen Aufrufs und Auftragsbudget werden getrennt betrachtet. |
| [Webhook](workflows/plan-approval.md) | Zustellung eines Ereignisses durch ein anderes System. Die Signatur sichert den Ereignisweg; Akteur, Aktion und Planbindung werden gesondert geprüft. |
| [Workflowprofil](workflows/run.md) | Regelsatz, der Ereignisse, Übergänge und zulässige Automatisierung für einen Auftrag bestimmt. |
| [Worktree](overview/reference-worker.md) | Separates Git-Arbeitsverzeichnis für einen bestimmten Stand, etwa für Implementierung oder Verifikation. |

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#glossar) |
