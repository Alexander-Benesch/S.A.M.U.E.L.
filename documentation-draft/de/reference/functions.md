# Funktionsindex

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Funktionsindex**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](../operations/debug.md) · [Meldungen von A bis Z](meldungen.md) · [Technische Gründe](gruende.md)

Die [Funktionsübersicht](../overview/features.md) erklärt die Produktfähigkeiten. Dieser Index erschließt die zugehörigen Bedien- und Fachreferenzen.

Über den Funktionsnamen zur Erklärung oder zur Bedienung wechseln. Für einen Fachausdruck ohne konkrete Bedienhandlung hilft das [Glossar](../glossary.md).

## A bis E

| Funktion | Aufgabe |
| --- | --- |
| [AST, Skeleton und Codekontext](../overview/reference-worker.md#was-das-skeleton-über-den-code-verrät) | Relevante Codebereiche strukturiert ermitteln und gezielt für ein Sprachmodell bereitstellen. |
| [Adapter ergänzen](../development/extensions.md#produktadapter-und-ausgehende-nachrichten) | Einen Modellanschluss implementieren, seine Auswahl registrieren und den Fehlerpfad testen. |
| [Audit-Trail](../overview/audit.md) | Dokumentiert erfasste Ereignisse, Entscheidungen und ihre Herkunft. |
| [Aufgabenbezogenes LLM-Routing](../overview/llm-routing.md) | Planung, Umsetzung, Review und Healing können unterschiedliche Anbieter und Modelle nutzen. |
| [Auto-Merge](../overview/review-merge.md) | Kann unter ausdrücklich erfüllten Voraussetzungen eine zulässige Übernahme automatisieren; standardmäßig deaktiviert. |
| [Benachrichtigungen](../overview/self-extensions.md) | Können Workflowereignisse über konfigurierte Anschlüsse wie Slack, Teams oder Webhooks weitergeben. |
| [Betriebs- und Dokumentationswerkzeuge](../overview/self-extensions.md) | Umfassen unter anderem Zustandsverwaltung, Changelog und die vorhandene Wiki-Projektion. |
| [CI- und Branchschutzprüfung](../overview/review-merge.md) | Berücksichtigt den erforderlichen Prüfstatus und die nativen Regeln des SCM. |
| [CLI und HTTP-API](../overview/dashboard.md) | Bieten Bedien-, Diagnose- und Integrationsmöglichkeiten. |
| [Cloud- und lokale Modelle](../overview/llm-routing.md) | Unterstützte Anbieter umfassen unter anderem OpenAI, Anthropic, DeepSeek, Gemini, OpenRouter, Ollama und LM Studio. |
| [Commitgebundene Nachweise](../overview/audit.md) | Verknüpfen Prüfergebnisse mit dem passenden Code-Stand und den jeweiligen Regeln. |
| [Compliance-Zuordnungen](../overview/audit.md) | Ordnen vorhandene technische Nachweise bestimmten Frameworks zu, ohne daraus automatisch Konformität abzuleiten. |
| [Datenschutz und Aufbewahrung](../overview/audit.md) | Filtert konfigurierte personenbezogene Muster vor Modellanfragen und zeigt, welche Daten eine Aufbewahrungsregel erfasst. |
| [Ereigniswiederholung und Fehlerwarteschlange](../overview/self-extensions.md) | Macht fehlgeschlagene Zustellungen sichtbar und erlaubt die gezielte erneute Zustellung an den betroffenen Empfänger. |
| [Erweiterungspunkte](../overview/self-extensions.md) | Ermöglichen zusätzliche Adapter und begrenzte Integrationen innerhalb der jeweils vorhandenen Verträge. |
| [Externe Kandidatenprüfung](../overview/external-evidence.md) | Prüft einen fremd erstellten Git-Stand gegen den menschlich freigegebenen Plan und bereits vorliegende passende Nachweise. |
| [Externe Prüfanschlüsse](../overview/external-evidence.md) | Der Gitea-Leser bewertet vorhandene Laufdaten. Der gesonderte Anschluss für externe Prüfaufträge ist deaktiviert und betrieblich noch nicht qualifiziert. |

## F bis L

| Funktion | Aufgabe |
| --- | --- |
| [Fallback-Routing](../overview/llm-routing.md) | Konfigurierte Ersatzrouten können bei bestimmten Providerfehlern verwendet werden. |
| [Freie Modellwahl](../overview/llm-routing.md) | Modell-IDs können unabhängig von einem festen Vorschlagskatalog eingegeben werden. |
| [Gitea- und GitHub-Anbindung](../overview/external-evidence.md) | Bindet Issues, Branches, Pull Requests und unterstützte SCM-Ereignisse ein. |
| [Healing](../overview/recovery.md) | Ein begrenzter automatischer Reparaturversuch für geeignete Kriterienfehler. |
| [Health, Self-Check und Diagnose](../overview/dashboard.md) | Unterstützen die Prüfung technischer Betriebs- und Workflowvoraussetzungen. |
| [Individuelle Prompts](../overview/llm-routing.md) | Arbeitsanweisungen können für einzelne Aufgaben und passende Anbieter- oder Modellkontexte angepasst werden. |
| [Integritätsprüfung](../overview/audit.md) | Ermöglicht die Überprüfung entsprechend gesicherter Auditprotokolle auf Veränderungen. |
| [Issue-basierte Planung](../overview/planning.md) | Aus Anforderungen werden strukturierte Pläne mit erlaubtem Änderungsumfang und prüfbaren Kriterien. |
| [Kosten- und Qualitätsinformationen](../overview/llm-routing.md) | Beobachteter Verbrauch, Kostenschätzungen und optionale Benchmarkdaten unterstützen die Modellauswahl, ohne sie automatisch vorzuschreiben. |
| [LLM- und Promptverwaltung](../overview/llm-routing.md) | Konfiguriert Anbieter, Modelle, Aufgabenrouten und Arbeitsanweisungen. |
| [LLM-Qualität und Kosten](../overview/llm-routing.md) | Stellt Verbrauch, Schätzwerte und vorhandene Qualitätsbeobachtungen dar. |
| [Lokale Testausführung](../overview/external-evidence.md) | Führt den vereinbarten Test mit einem passenden, verfügbaren Runner in einer separaten Arbeitskopie aus. |

## M bis R

| Funktion | Aufgabe |
| --- | --- |
| [Manuelle Modellübergabe](../overview/llm-routing.md) | Tauscht Modellanfrage und Antwort über Dateien aus, wenn kein direkter Anbieteraufruf genutzt wird. |
| [Menschliche Freigaben](../overview/planning.md) | Berechtigte Personen genehmigen Pläne und bestätigen erforderliche fachliche Kriterien. |
| [Modellherkunft und Commit-Signatur](../overview/audit.md) | Git-Vermerke können die Modellbeteiligung ausweisen. Eine gesondert konfigurierte Signatur macht die Herkunft eines Commits prüfbar. |
| [Planprüfung und Begrenzung des Modellkontexts](../overview/reference-worker.md#vom-auftrag-zu-den-passenden-dateien) | Prüft Dateianker und Kriterien vor der Umsetzung. Bei großen Dateien kann das Modell einzelne Zeilenbereiche nachfordern. |
| [Private Installation und Versionswechsel](../overview/self-extensions.md) | Bereitet eine bestimmte Version und erforderliche Sicherungen vor. Die Aktivierung am Host erfolgt gesondert durch den Betreiber. |
| [Projektbindung und Konfigurationswechsel](../overview/dashboard.md) | Trennt gespeicherte Projekteinstellungen, aktive Bindung und Betriebsstart. Modellrouten und Prompts lassen sich im Leerlauf gemeinsam prüfen und aktivieren. |
| [Recovery und Arbeitsbereiche](../overview/recovery.md) | Hilft, einen unterbrochenen Lauf mit Git und SCM abzugleichen, Arbeitsbereiche zu prüfen oder in Quarantäne zu nehmen und einen gesicherten Zustand kontrolliert wiederherzustellen. |
| [Referenz-Worker](../overview/reference-worker.md) | Mitgelieferte KI-gestützte Codebearbeitung, getrennt vom Governance-Core. |
| [Replan](../overview/recovery.md) | Erstellt bei geänderten Anforderungen oder fehlerhafter Planung einen neuen Plan. |
| [Resume](../overview/recovery.md) | Kann unterstützte unterbrochene Abschlussschritte kontrolliert fortsetzen. |
| [Rollen und Berechtigungen](../overview/dashboard.md) | Trennen Identitätsverwaltung, Betrieb, Audit und Beobachtung. |
| [Rückfragen und Klärung](../overview/planning.md) | Unklare Anforderungen können vor der Umsetzung geklärt und an die Planfassung gebunden werden. |

## S bis Z

| Funktion | Aufgabe |
| --- | --- |
| [SARIF-Export](../overview/audit.md) | Ermöglicht die Ausgabe ausgewählter Sicherheitsbefunde in einem standardisierten Format. |
| [Schutz vor riskanten Aufträgen und Git-Aktionen](../overview/checks.md) | Markiert verdächtige Anweisungen im Auftrag. Für eigene Git-Aufrufe gelten gesonderte Schranken gegen destruktive Aktionen. |
| [SCM-Ereignisse und Berechtigungsdiagnose](../overview/dashboard.md) | Ordnet Webhook-Zustellungen ein und zeigt, welche konkreten SCM-Operationen mit den eingerichteten Rechten gelingen. |
| [Scopekontrolle](../overview/checks.md) | Prüft den tatsächlichen Codeunterschied gegen den genehmigten Änderungsumfang. |
| [Security- und Compliance-Ansichten](../overview/audit.md) | Erschließen vorhandene Sicherheitsereignisse und deren technische Einordnung. |
| [Security-Funktionen](../overview/checks.md) | Beinhaltet vorhandene Secret-Prüfungen, Sicherheitsereignisse und technische Zuordnungen zu OWASP-Risikokategorien. |
| [Self-Mode](../overview/self-mode.md#vom-auftrag-zum-änderungskandidaten) | Bearbeitet den eigenen Produktquellcode mit gesonderter Planfreigabe. Der Einsatz ist bis zur Stabilisierung zurückgestellt. |
| [Sieben Akzeptanzkriterienarten](../overview/planning.md) | Prüfen Dateien, Textvorkommen, Python-Importe, gezielte Tests und erforderliche menschliche Abnahmen. |
| [Strukturierte Codeänderungen](../overview/reference-worker.md#wie-aus-codekontext-eine-änderung-wird) | Patches anwenden, Zielpfade kontrollieren und fehlgeschlagene Bearbeitungsschritte im verwalteten Arbeitsbereich zurücknehmen. |
| [Strukturiertes Produktreview](../overview/review-merge.md) | Beurteilt den konkreten Änderungskandidaten im unterstützten Workflow. |
| [Tokenbudgets](../overview/llm-routing.md) | Begrenzungen für Modellantworten und den Verbrauch eines Workflows. |
| [Vier zusätzliche Prüfadapter](../overview/checks.md) | Ergänzen Geheimnis- und Pfadschutz sowie Hinweise zur Python-Importauflösung und dateibezogenen Testabdeckung. |
| [Watch und automatische Auftragsauswahl](../overview/profiles.md) | Geeignete Issues können anhand vorhandener Regeln und Risikobewertungen zur Bearbeitung ausgewählt werden. |
| [Web-Dashboard](../overview/dashboard.md) | Zeigt Workflowfortschritt, Freigaben, Ergebnisse, Status und Blockiergründe. |
| [Wiederholung und Anbietersperre](../overview/llm-routing.md) | Wiederholt vorübergehend fehlgeschlagene Aufrufe nach Konfiguration und nimmt wiederholt gestörte Anbieter zeitweise aus der Route. |
| [Workflowprofile](../overview/profiles.md) | Unterschiedliche Profile steuern Planung, Automatisierung, Freigaben und weitere Schritte. |
| [Zeitabhängige Modellrouten](../overview/llm-routing.md) | Modellzuordnungen lassen sich für definierte Zeitfenster konfigurieren. |

## Weitere Suchbegriffe aus der Bestandsaufnahme

### Auftrag und menschliche Entscheidungen

[Issue übernehmen und Ausgangsstand sichern](../workflows/plan-approval.md#rückfragen-und-planfassung) · [Anforderungen klären](../workflows/plan-approval.md#rückfragen-und-planfassung) · [Erfolg vorab definieren](../overview/planning.md) · [Plan autorisieren](../workflows/plan-approval.md#plan-freigeben) · [Fachliche Abnahme und Review trennen](../workflows/plan-approval.md#manuelles-kriterium-abnehmen) · [Versuch beenden und neu planen](../workflows/recovery.md#replan)

### Ablaufprofile und Automatisierung

[standard](../workflows/run.md#welches-profil-passt) · [watch](../workflows/run.md#welches-profil-passt) · [chat](../workflows/run.md#welches-profil-passt) · [autonomous](../workflows/run.md#welches-profil-passt) · [night](../workflows/run.md#welches-profil-passt) · [patch](../workflows/run.md#welches-profil-passt) · [self](../workflows/run.md#self-mode)

### Referenz-Worker, Codeverständnis und Bearbeitung

[Dateiauswahl im richtigen Projekt](../overview/reference-worker.md#vom-auftrag-zu-den-passenden-dateien) · [Planpfade, Suchwörter und Symbole verbinden](../overview/reference-worker.md#vom-auftrag-zu-den-passenden-dateien) · [Python strukturell erschließen](../overview/reference-worker.md#was-das-skeleton-über-den-code-verrät) · [JavaScript und TypeScript erschließen](../overview/reference-worker.md#was-das-skeleton-über-den-code-verrät) · [Go, SQL und Konfiguration überblicken](../overview/reference-worker.md#was-das-skeleton-über-den-code-verrät) · [Modellkontext zusammenstellen](../overview/reference-worker.md#wie-aus-codekontext-eine-änderung-wird) · [Strukturierte Änderungen anwenden](../overview/reference-worker.md#wie-aus-codekontext-eine-änderung-wird) · [Quellcode sicher übergeben](../overview/reference-worker.md#was-der-worker-übergibt-und-wer-entscheidet) · [Fremd erzeugten Stand prüfen](../overview/external-evidence.md)

### Sprachmodelle, Arbeitsanweisungen und Messwerte

[Anbieter anschließen](../overview/llm-routing.md#für-jede-aufgabe-ein-passendes-modell) · [Manuelle Modellbrücke](../overview/llm-routing.md#für-jede-aufgabe-ein-passendes-modell) · [Aufgabe und Zeitfenster routen](../overview/llm-routing.md#welche-route-beim-aufruf-gilt) · [Transportfehler behandeln](../overview/llm-routing.md#welche-route-beim-aufruf-gilt) · [Prompts verwalten](../overview/llm-routing.md#prompts-anpassen-und-aktivieren) · [Ausgabe und Workflowverbrauch begrenzen](../overview/llm-routing.md#verbrauch-kosten-und-qualität-beurteilen) · [Modelle vorschlagen und Preise einordnen](../overview/llm-routing.md#verbrauch-kosten-und-qualität-beurteilen) · [Tatsächliche Qualität beobachten](../overview/llm-routing.md#verbrauch-kosten-und-qualität-beurteilen)

### Prüfen, entscheiden und belegen

[Kriterien und Pflichtprüfungen auswerten](../assurance/acceptance.md) · [Einmalige Reparatur](../workflows/recovery.md#healing) · [Review des vollständigen Diffs](../overview/review-merge.md) · [Merge und Konkurrenz zwischen Änderungen](../workflows/review.md) · [Übernahme nachträglich zuordnen](../assurance/evidence.md#die-bindung-rekonstruieren) · [Integrität und Herkunft untersuchen](../assurance/evidence.md#audit-und-herkunft) · [Privacy, Sicherheitsbefunde und Zuordnungen](../assurance/security.md) · [Aufbewahrung, Anonymisierung und Replay](../operations/privacy.md#aufbewahrung-und-erneute-ableitung) · [Git-Attribution und Signatur](../assurance/evidence.md#audit-und-herkunft) · [Technische Frameworkzuordnung](../assurance/security.md#sarif-owasp-und-frameworks) · [Betriebsgeheimnisse bereitstellen](../operations/privacy.md#daten-vor-der-übergabe-schützen) · [Kompatibilitäts- und Diagnosecode erkennen](../development/architecture.md#zustände-und-vertrauensgrenzen)

### Werkzeuge, Scanner und Ausführungsumgebungen

[SCM für die Zusammenarbeit](../operations/project.md) · [Webhook und ergänzendes Polling](../development/integrations.md#scm-ereignisse-und-berechtigungen) · [Bereits gelaufene Gitea-CI lesen](../overview/external-evidence.md#funktionsweise) · [Externe Prüfung beauftragen](../overview/external-evidence.md#externe-prüfungen) · [Tests lokal ausführen](../assurance/acceptance.md#test-auswählen-und-auswerten) · [Externe Sicherheitswerkzeuge einordnen](../assurance/security.md) · [Ausführung eingrenzen](../overview/external-evidence.md#externe-prüfungen) · [Ereignisse außerhalb des Produkts melden](../development/extensions.md#produktadapter-und-ausgehende-nachrichten) · [Port oder Datenconsumer erweitern](../development/extensions.md) · [Standardformate nutzbar machen](../development/integrations.md#den-passenden-eingang-wählen)

### Betrieb, Wiederherstellung und ergänzende Produktfunktionen

[Einzelprojekt installieren](../getting-started/install.md) · [Release wechseln](../operations/maintenance.md) · [Produktionskonfiguration schützen](../operations/configuration.md) · [Identitäten wechseln und wiederherstellen](../operations/dashboard.md#benutzer-und-automation-einrichten) · [Arbeitsbereiche sichern](../operations/diagnostics.md#zustand-und-arbeitsbereiche-sichern) · [Wiederanlauf und Restore](../operations/restore.md) · [Prozessstörungen untersuchen](../operations/diagnostics.md) · [Self-Mode untersuchen](../workflows/run.md#self-mode) · [Änderungsübersicht erzeugen](../development/extensions.md#changelog-und-wiki) · [Wiki und statische Dokumentation publizieren](../development/extensions.md#statische-dokumentclaims-liefern)

## Einzelprüfungen und Bedienzugänge

[Alle 13 Gates und vier Prüfadapter](../assurance/gates.md) · [Sieben Kriterienarten](../assurance/acceptance.md) · [Einzelne Control-IDs](../assurance/controls.md) · [Dashboardansichten](../operations/dashboard.md) · [Befehle](cli.md) · [API nach Pfad und Berechtigung](api.md) · [Konfiguration](configuration.md) · [Zustände und Ereignisse](state.md) · [Felder und Verträge](contracts.md) · [Attribution und Aufbewahrung](../operations/privacy.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#funktionsindex) |
