# Governance-Controls nachschlagen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Prüfungen und Nachweise](index.md) → **Governance-Controls nachschlagen**
<!-- /Pfadanzeige -->

Die folgenden 61 Kontrollpositionen ergänzen die [13 Gates und vier Prüfadapter](gates.md). Über die Kontroll-ID lassen sich das Verhalten, der Fehlerfall und die zuständige Codefundstelle nachschlagen. Implementierung, Aktivierung und nachgewiesene Wirkung können voneinander abweichen. Für eine Abnahme die dort angegebene Profilwirkung am tatsächlich verwendeten Stand prüfen.

**Einstieg über die Prüffrage**

- Warum kam ein Auftrag schon vor dem Modellaufruf zum Stillstand? [Planvalidierung und Budgetzulassung](#kontext-planung-und-umsetzung).
- Warum wurde ein Kandidat gesperrt? [Gates am Code](gates.md) und [lokaler Schutz vor der Übergabe](#schutz-und-lokaler-qualitätsvorlauf).
- Darf eine frühere Freigabe nach einem neuen Commit noch den Merge tragen? [Prüfgegenstand, Freigabe und erneute Head-Prüfung](#auftrag-entscheidung-und-wiederanlauf).
- Was lässt sich nach einer fehlgeschlagenen Zustellung belegen? [Ereignisverarbeitung und Beobachtung](#ereignisverarbeitung-und-beobachtung). Die Wirkungsspalte unterscheidet Kontrollen, die eine Aktion sperren, von Einträgen, die sie protokollieren.

## Kontext, Planung und Umsetzung

| Kontroll-ID | Funktion | Prüfgegenstand | Wirkung am dokumentierten Stand |
| --- | --- | --- | --- |
| [Keyword-, Plan- und Symbol-basierte Kontextauswahl (INPUT-CONTEXT-SELECTION)](#keyword--plan--und-symbol-basierte-kontextauswahl-input-context-selection) | Keyword-, Plan- und Symbol-basierte Kontextauswahl | Den an den Referenz-Worker übergebenen Repository-Kontext begrenzen. | `implemented`. `reference-worker` enforced. |
| [Pre-LLM Context-Größen- und Präsenzprüfung (INPUT-CONTEXT-VALIDATION)](#pre-llm-context-größen--und-präsenzprüfung-input-context-validation) | Pre-LLM Context-Größen- und Präsenzprüfung | Offensichtlich leeren oder übergroßen Worker-Kontext vor dem LLM-Aufruf stoppen. | `implemented`. `reference-worker` enforced. |
| [Konfigurierbarer PII-Prompt-Sanitizer (INPUT-PII-SANITIZER)](#konfigurierbarer-pii-prompt-sanitizer-input-pii-sanitizer) | Konfigurierbarer PII-Prompt-Sanitizer | Konfigurierte PII-Muster in User-Nachrichten vor Provideraufrufen ersetzen. | `implemented`. `pii_scrubbing.enabled=true` enforced, `pii_scrubbing.enabled=false-or-missing` disabled. |
| [Zentrale Prompt-Guard-Header der Worker-Slices (INPUT-PROMPT-GUARD-HEADER)](#zentrale-prompt-guard-header-der-worker-slices-input-prompt-guard-header) | Zentrale Prompt-Guard-Header der Worker-Slices | LLM-Prompts um unveränderliche Sicherheitsanweisungen ergänzen. | `implemented`. `reference-worker-llm-prompts` advisory. |
| [Struktur- und Skeleton-basierte Planvalidierung (INPUT-PLAN-VALIDATION)](#struktur--und-skeleton-basierte-planvalidierung-input-plan-validation) | Struktur- und Skeleton-basierte Planvalidierung | Offensichtlich unvollständige oder unzulässige LLM-Pläne vor der Implementation stoppen oder erneut erzeugen. | `implemented`. `reference-worker-planning` enforced. |
| [Plan-Pre-Check und Komplexitätssignal (INPUT-PLAN-PRECHECK)](#plan-pre-check-und-komplexitätssignal-input-plan-precheck) | Plan-Pre-Check und Komplexitätssignal | Plan/Skeleton-/AC-Widersprüche vor der Implementation erkennen und zu breite Pläne markieren. | `implemented`. `reference-worker-planning` enforced, `complexity-only` advisory. |
| [Strukturierter Patch-Parser und dateitypbezogener Applier (EXEC-PATCH-APPLY)](#strukturierter-patch-parser-und-dateitypbezogener-applier-exec-patch-apply) | Strukturierter Patch-Parser und dateitypbezogener Applier | LLM-Ausgaben in begrenzte Dateiänderungen übersetzen, vorhandene dateitypbezogene Prüfungen vor dem Write ausführen und fachlich abgelehnte Patches mutationsfrei halten. | `implemented`. `reference-worker` enforced. |
| [Atomarer Workspace des Implementation-LLM-Loops (EXEC-IMPLEMENTATION-WORKSPACE-TRANSACTION)](#atomarer-workspace-des-implementation-llm-loops-exec-implementation-workspace-transaction) | Atomarer Workspace des Implementation-LLM-Loops | Verhindern, dass ein insgesamt fehlgeschlagener Implementation-Loop seine zuvor angewendeten Teilpatches an einen späteren Run vererbt. | `implemented`. `reference-worker-implementation-loop` enforced. |
| [Projektwurzel- und Git-Control-Plane-gebundene Patchziele (SEC-IMPLEMENTATION-PATCH-TARGET-BOUNDARY)](#projektwurzel--und-git-control-plane-gebundene-patchziele-sec-implementation-patch-target-boundary) | Projektwurzel- und Git-Control-Plane-gebundene Patchziele | Verhindern, dass unvertrauenswürdige strukturierte oder textuelle LLM-Patchziele vor dem Candidate-Commit außerhalb der Projektwurzel oder in die lokale Git-Control-Plane lesen oder schreiben. | `implemented`. `reference-worker-implementation-loop` enforced. |
| [Provider- und taskbezogenes LLM-Ausgabebudget (EXEC-TOKEN-OUTPUT-BUDGET)](#provider--und-taskbezogenes-llm-ausgabebudget-exec-token-output-budget) | Provider- und taskbezogenes LLM-Ausgabebudget | Die maximale sichtbare LLM-Ausgabe pro Call begrenzen. | `implemented`. `active-llm-chain` enforced. |
| [Persistente kumulative Tokenzulassung je Workflowauftrag (AUTH-WORKFLOW-TOKEN-BUDGET)](#persistente-kumulative-tokenzulassung-je-workflowauftrag-auth-workflow-token-budget) | Persistente kumulative Tokenzulassung je Workflowauftrag | Jeden Planning-, Retry- und Fallback-Providerattempt vor der Sendung aus einer dauerhaft gebundenen Tokenzulassung decken. | `implemented`. `issue-bound active LLM chain` enforced. |
| [Konfigurierter Retry für transiente Providerfehler (EXEC-LLM-RETRY)](#konfigurierter-retry-für-transiente-providerfehler-exec-llm-retry) | Konfigurierter Retry für transiente Providerfehler | Transiente Rate-Limit-, 5xx- und Netzwerkfehler begrenzt wiederholen. | `implemented`. `retry.enabled=true` enforced, `retry.enabled=false` disabled. |
| [Geordneter LLM-Provider-Fallback (EXEC-LLM-FALLBACK)](#geordneter-llm-provider-fallback-exec-llm-fallback) | Geordneter LLM-Provider-Fallback | Nach Providerfehlern einen explizit konfigurierten Folgeprovider versuchen. | `implemented`. `configured-fallback-list` enforced, `no-fallback` not_applicable. |
| [LLM-Provider Circuit Breaker (EXEC-CIRCUIT-BREAKER)](#llm-provider-circuit-breaker-exec-circuit-breaker) | LLM-Provider Circuit Breaker | Wiederholte Providerfehler zeitweise stoppen. | `implemented`. `active-llm-chain` enforced. |

## Ereignisverarbeitung und Beobachtung

| Kontroll-ID | Funktion | Prüfgegenstand | Wirkung am dokumentierten Stand |
| --- | --- | --- | --- |
| [Persistente Dead-Letter-Queue für Event-Subscriberfehler (EVID-DEAD-LETTER-QUEUE)](#persistente-dead-letter-queue-für-event-subscriberfehler-evid-dead-letter-queue) | Persistente Dead-Letter-Queue für Event-Subscriberfehler | Fehlgeschlagene Event-Subscriberaufrufe sichtbar und manuell replaybar halten. | `implemented`. `event-subscriber-exception` telemetry. |
| [Event-Sequenztracking mit expliziter Validierungsfunktion (EVID-SEQUENCE-TRACKER)](#event-sequenztracking-mit-expliziter-validierungsfunktion-evid-sequence-tracker) | Event-Sequenztracking mit expliziter Validierungsfunktion | Eventfolgen aufzeichnen und bei expliziter Erwartung vergleichen. | `experimental`. `shipped-workflows-recording` telemetry, `sequence-enforcement` disabled. |
| [Bus-Idempotenz-Deduplizierung (MW-IDEMPOTENCY)](#bus-idempotenz-deduplizierung-mw-idempotency) | Bus-Idempotenz-Deduplizierung | Wiederholte Commands/Events mit demselben Idempotency-Key innerhalb der TTL nicht erneut ausführen. | `implemented`. `bus-messages-with-key` enforced. |
| [Bus-AuditMiddleware (MW-AUDIT)](#bus-auditmiddleware-mw-audit) | Bus-AuditMiddleware | Bus-Nachrichten, Laufzeit und Fehlertyp an konfigurierte Audit-Sinks senden. | `implemented`. `configured-audit-sink` telemetry. |
| [Bus-Exception-zu-WorkflowAborted-Abbildung (MW-ERROR)](#bus-exception-zu-workflowaborted-abbildung-mw-error) | Bus-Exception-zu-WorkflowAborted-Abbildung | Unhandled Handler-Exceptions als sicheren Workflowabbruch sichtbar machen. | `implemented`. `bus-handler-exceptions` enforced. |
| [Bus-Laufzeitmetriken (MW-METRICS)](#bus-laufzeitmetriken-mw-metrics) | Bus-Laufzeitmetriken | Bus-Aufrufe und Laufzeiten beobachten. | `implemented`. `bus` telemetry. |

## Schutz und lokaler Qualitätsvorlauf

| Kontroll-ID | Funktion | Prüfgegenstand | Wirkung am dokumentierten Stand |
| --- | --- | --- | --- |
| [Normalisiertes Prompt-Injection-Risikosignal (SEC-PROMPT-INJECTION-SIGNAL)](#normalisiertes-prompt-injection-risikosignal-sec-prompt-injection-signal) | Normalisiertes Prompt-Injection-Risikosignal | Einfache verdächtige Phrasen als Risikosignal erkennen. | `implemented`. `reference-worker-llm-prompts` advisory. |
| [Aktionsnahe destruktive Core-Git-Policy (SEC-COMMAND-SAFETY)](#aktionsnahe-destruktive-core-git-policy-sec-command-safety) | Aktionsnahe destruktive Core-Git-Policy | Force-Push und Hard-Reset über den von S.A.M.U.E.L. genutzten Git-Ausführungspfad verhindern. | `implemented`. `samuel-core-git` enforced. |
| [Self-Workflow lokaler Quality-Preflight (QUAL-LOCAL-EVIDENCE)](#self-workflow-lokaler-quality-preflight-qual-local-evidence) | Self-Workflow lokaler Quality-Preflight | Konfigurierte IQualityCheck-Adapter für geänderte Dateien ausführen. | `implemented`. `workflow:self` enforced, `other-shipped-workflows` not_applicable. |

## Auftrag, Entscheidung und Wiederanlauf

| Kontroll-ID | Funktion | Prüfgegenstand | Wirkung am dokumentierten Stand |
| --- | --- | --- | --- |
| [Freigegebener strukturierter Acceptance Contract (PROC-ACCEPTANCE-CONTRACT)](#freigegebener-strukturierter-acceptance-contract-proc-acceptance-contract) | Freigegebener strukturierter Acceptance Contract | Freigegebene Kriterien mit stabilen IDs, Scope und manueller/automatischer Semantik an den Candidate binden. | `implemented`. `create-pr` enforced. |
| [Unveränderlicher Candidate-Prüfgegenstand (PROC-EVALUATION-SUBJECT)](#unveränderlicher-candidate-prüfgegenstand-proc-evaluation-subject) | Unveränderlicher Candidate-Prüfgegenstand | Repository, Base, Head, Contract und Policy für alle Gate-Ergebnisse identisch binden. | `implemented`. `all-create-pr-workflows` enforced. |
| [Passive Prüfung eines bestehenden Git-Candidates (PROC-PASSIVE-CANDIDATE-SUBMISSION)](#passive-prüfung-eines-bestehenden-git-candidates-proc-passive-candidate-submission) | Passive Prüfung eines bestehenden Git-Candidates | Einen vorhandenen Candidate operatorgebunden prüfen, ohne dem Aufrufer Approval-, Policy-, PR-, Implementierungs- oder Healingauthority zu verleihen. | `implemented`. `operator-candidate-submit` enforced. |
| [Gebundene externe Candidate-Verifikation (PROC-BOUND-EXECUTION-PROVIDER)](#gebundene-externe-candidate-verifikation-proc-bound-execution-provider) | Gebundene externe Candidate-Verifikation | Candidatekontrollierte automatische Akzeptanzprüfung über einen schmalen externen Execution Provider ausführen, ohne Request-, Subject-, Gate-, Healing- oder Recoveryauthority an Candidate oder Provider abzugeben. | `experimental`. `explicit-candidate-request` disabled, `reference-worker-create-pr` disabled. |
| [PR-Head-Revalidierung vor Evidence und Auto-Merge (PROC-PR-HEAD-REVALIDATION)](#pr-head-revalidierung-vor-evidence-und-auto-merge-proc-pr-head-revalidation) | PR-Head-Revalidierung vor Evidence und Auto-Merge | Veraltete Gate-Evidence bei verändertem PR-Head widerrufen. | `implemented`. `pr-created` enforced, `gitea-expected-head-auto-merge` enforced. |
| [Strukturierter Reviewentscheid und erwarteter-Head-Merge (PROC-BOUND-REVIEW-MERGE)](#strukturierter-reviewentscheid-und-erwarteter-head-merge-proc-bound-review-merge) | Strukturierter Reviewentscheid und erwarteter-Head-Merge | Nur ein an Subject, Diff, Policy, Tool und Prompt gebundener Review-Pass darf einen optionalen Mergeversuch anfordern; die native SCM-Authority entscheidet die Wirkung. | `experimental`. `structured-review-standard-autonomous` enforced, `auto-merge-default` disabled, `expected-head-qualification-default` disabled, `gitea-native-expected-head` enforced. |
| [Workflowabhängige menschliche Planfreigabe (PROC-HUMAN-PLAN-APPROVAL)](#workflowabhängige-menschliche-planfreigabe-proc-human-plan-approval) | Workflowabhängige menschliche Planfreigabe | Implementation in kontrollierten Workflows erst nach status:approved starten. | `implemented`. `standard/watch/self/chat` enforced, `autonomous/night/patch-clear-initial-plan` not_applicable, `autonomous/night/patch-clarified-plan` enforced. |
| [Fail-closed Watch-Dispatch-Ergebnis (PROC-WATCH-OUTCOME)](#fail-closed-watch-dispatch-ergebnis-proc-watch-outcome) | Fail-closed Watch-Dispatch-Ergebnis | Polling- und CI-Aufrufern nur tatsächlich beobachtete Workflowausgänge als erfolgreiche Planung oder Freigabe melden. | `implemented`. `watch-scan-and-once-exit` enforced. |
| [Tagbasierter ACVerificationHandler (PROC-AC-VERIFIER)](#tagbasierter-acverificationhandler-proc-ac-verifier) | Tagbasierter ACVerificationHandler | Automatische DIFF/EXISTS/IMPORT/GREP/TEST-Kriterien auswerten, TEST-Runner-Readiness vor Candidate-Erzeugung belegen und MANUAL als getrennte menschliche Readiness ausweisen. | `implemented`. `planning-dry-run` advisory, `create-pr` enforced. |
| [Sterile Candidate-Prozessumgebung (PROC-CANDIDATE-ENVIRONMENT)](#sterile-candidate-prozessumgebung-proc-candidate-environment) | Sterile Candidate-Prozessumgebung | Candidate-IMPORT- und TEST-Prozesse ohne geerbte Agent-Credentials, Git-Pfadoverrides oder Benutzerprofile starten. | `implemented`. `candidate-import-and-test` enforced. |
| [Gebundene Gate-Profilauflösung (PROC-AUTHORITY-PROFILE)](#gebundene-gate-profilauflösung-proc-authority-profile) | Gebundene Gate-Profilauflösung | Workflow, Gate-Profil und gebundenes Healing vor dem Runtime-Wiring als einzigen Autoritätspfad festlegen. | `implemented`. `standard:default-or-audit` enforced, `self:self` enforced. |
| [Gebundene nicht bindende Qualitätsbeobachtung (PROC-WEIGHTED-SCORING)](#gebundene-nicht-bindende-qualitätsbeobachtung-proc-weighted-scoring) | Gebundene nicht bindende Qualitätsbeobachtung | Gebundene Gate-11-Evidence replaybar auf vier beobachtete Kategorien abbilden, ohne daraus Freigabeautorität abzuleiten. | `implemented`. `runtime` telemetry. |
| [Einmaliges Healing aus gebundener Acceptance-Evidence (PROC-BOUND-HEALING)](#einmaliges-healing-aus-gebundener-acceptance-evidence-proc-bound-healing) | Einmaliges Healing aus gebundener Acceptance-Evidence | Einen eindeutig behebbaren einzelnen Gate-11-Fehler genau einmal am tatsächlich fehlgeschlagenen Candidate fortsetzen. | `implemented`. `runtime` enforced. |
| [Gemeinsamer Git-Worktree-Lifecycle für Run und Verifikation (PROC-WORKTREE-LIFECYCLE)](#gemeinsamer-git-worktree-lifecycle-für-run-und-verifikation-proc-worktree-lifecycle) | Gemeinsamer Git-Worktree-Lifecycle für Run und Verifikation | Candidate-Mutation und commitgebundene Verifikation in getrennten, gemeinsam verwalteten Git-Worktrees ausführen, ohne eine Prozesssandbox zu behaupten. | `implemented`. `implementation-and-gate11` enforced. |
| [Gebundene Finalisierung nach Prozessneustart (PROC-BOUND-FINALIZATION-RESUME)](#gebundene-finalisierung-nach-prozessneustart-proc-bound-finalization-resume) | Gebundene Finalisierung nach Prozessneustart | Begonnene Commit-, Push-, Gate- und PR-Finalisierung nach hartem Prozessabbruch ohne doppelte externe Wirkung oder Adoption fremden Zustands fortsetzen. | `implemented`. `bootstrap-watch-operator` enforced. |
| [Transaktionaler lokaler Autoritätszustand mit Restore-Witness (STATE-AUTHORITY-PERSISTENCE)](#transaktionaler-lokaler-autoritätszustand-mit-restore-witness-state-authority-persistence) | Transaktionaler lokaler Autoritätszustand mit Restore-Witness | Claims, gebundene Finalisierungszustände und externe Wirkungsabsichten restartfest und fail-closed speichern. | `implemented`. `runtime-state` enforced. |

## Beobachtung, Lieferkette und Betrieb

| Kontroll-ID | Funktion | Prüfgegenstand | Wirkung am dokumentierten Stand |
| --- | --- | --- | --- |
| [Outcome-gebundene Workflow-Stage-Darstellung (EVID-DASHBOARD-WORKFLOW-OUTCOME)](#outcome-gebundene-workflow-stage-darstellung-evid-dashboard-workflow-outcome) | Outcome-gebundene Workflow-Stage-Darstellung | Im Operator-Dashboard nur Outcomes anzeigen, die durch passende Gate-, Attempt- oder SCM-Evidence belegt sind. | `implemented`. `dashboard-workflow-detail` telemetry. |
| [Flache Audit-Payload-Secret-Redaktion (EVID-AUDIT-REDACTION)](#flache-audit-payload-secret-redaktion-evid-audit-redaction) | Flache Audit-Payload-Secret-Redaktion | Einige Tokenmuster vor Audit-Sink-Ausgabe schwärzen. | `implemented`. `audit-middleware` enforced. |
| [Optionale JSONL-HMAC-Kette (EVID-AUDIT-HMAC)](#optionale-jsonl-hmac-kette-evid-audit-hmac) | Optionale JSONL-HMAC-Kette | Nachträgliche Änderungen an aufeinanderfolgenden JSONL-Records erkennbar machen. | `implemented`. `SAMUEL_AUDIT_HMAC_KEY=set` telemetry, `key-missing` disabled. |
| [Write-only SARIF-Findings-Export (EVID-SARIF-EXPORT)](#write-only-sarif-findings-export-evid-sarif-export) | Write-only SARIF-Findings-Export | Events mit OWASP-Finding als SARIF 2.1.0 ausgeben. | `implemented`. `sarif-sink-enabled` telemetry. |
| [Externe SCM-Check-Advisory-Bewertung (EVID-SCM-CHECK-ADVISORY)](#externe-scm-check-advisory-bewertung-evid-scm-check-advisory) | Externe SCM-Check-Advisory-Bewertung | Einen vorhandenen Providerlauf begrenzt lesen, an einen EvaluationSubject binden und ohne Freigabewirkung bewerten. | `implemented`. `gitea-existing-run-pull` advisory. |
| [Optionale Webhook-HMAC-Verifikation (SCM-WEBHOOK-HMAC)](#optionale-webhook-hmac-verifikation-scm-webhook-hmac) | Optionale Webhook-HMAC-Verifikation | Webhook-Payloads bei konfiguriertem Secret authentisieren. | `implemented`. `SLICE_HMAC_KEY=set` enforced, `key-missing` disabled. |
| [Optionale Context-Ausgabe-HMAC ohne Konsumentenprüfung (EVID-CONTEXT-HMAC)](#optionale-context-ausgabe-hmac-ohne-konsumentenprüfung-evid-context-hmac) | Optionale Context-Ausgabe-HMAC ohne Konsumentenprüfung | BuildContext-Ausgabe optional signieren. | `experimental`. `shipped-workflows` telemetry. |
| [Installierter Console-Entry-Point als Prozessherkunft (SEC-INSTALLED-CLI-ENTRYPOINT)](#installierter-console-entry-point-als-prozessherkunft-sec-installed-cli-entrypoint) | Installierter Console-Entry-Point als Prozessherkunft | Verhindern, dass ein unvertrauenswürdiges Working Directory die ausgeführte S.A.M.U.E.L.-Distribution durch ein gleichnamiges Python-Paket ersetzt. | `implemented`. `installed-console-script` enforced, `generated-systemd-unit` enforced, `runtime-container` enforced, `python-module-from-untrusted-working-directory` disabled. |
| [Manifestgebundene lokale Release-Aktivierung (OPS-ATOMIC-LOCAL-RELEASE)](#manifestgebundene-lokale-release-aktivierung-ops-atomic-local-release) | Manifestgebundene lokale Release-Aktivierung | Einen lokalen Produktstand vollständig ersetzen, ohne Operator-Konfiguration, State, Evidence, Workspaces oder Erweiterungen zu überschreiben. | `implemented`. `local-wheel-release` enforced, `development-editable-install` not_applicable, `oci-release` not_applicable. |
| [Nativer Required CI Check am PR-Mergepunkt (SCM-REQUIRED-HEAD-CHECK)](#nativer-required-ci-check-am-pr-mergepunkt-scm-required-head-check) | Nativer Required CI Check am PR-Mergepunkt | Merge in main ohne erfolgreichen, exakt konfigurierten Required-Check-Status für den aktuellen PR-Head verhindern. | `implemented`. `audited-gitea-pr-merge` enforced, `other-installations` not_applicable. |
| [Schutz vor normalen direkten Pushes auf main (SCM-DIRECT-PUSH-PROTECTION)](#schutz-vor-normalen-direkten-pushes-auf-main-scm-direct-push-protection) | Schutz vor normalen direkten Pushes auf main | Jede Änderung an main durch den geschützten Mergepfad zwingen. | `implemented`. `audited-gitea` enforced, `other-installations-before-doctor-proof` disabled. |
| [Digestgebundener Retention-Vertrag mit deaktiviertem Vollzugsfundament (PRIV-RETENTION-REPORT)](#digestgebundener-retention-vertrag-mit-deaktiviertem-vollzugsfundament-priv-retention-report) | Digestgebundener Retention-Vertrag mit deaktiviertem Vollzugsfundament | Gespeicherte Kategorien, Zeitanker, Feldklassifikation und Schutzgründe vollständig sichtbar machen und einen einzelnen Löschplan ausschließlich nach expliziter, gebundener Operatorfreigabe ausführen. | `implemented`. `retention-stage-5b-report` advisory, `retention-stage-5c-score-derivations` disabled. |
| [Expliziter Operator-Konfigurationsmodus und Produktions-Freeze (OPS-CONFIGURATION-FREEZE)](#expliziter-operator-konfigurationsmodus-und-produktions-freeze-ops-configuration-freeze) | Expliziter Operator-Konfigurationsmodus und Produktions-Freeze | Allgemeine Setupwrites in Production sperren und freigegebene LLM-Einstellungen nur im exklusiven Dashboard-Konfigurationsmodus bei abgeschlossenem Workflowbestand ändern. | `experimental`. `dashboard-production` enforced, `operator-setup-process` enforced, `registered-llm-configuration-session` enforced. |
| [Lokaler Dashboard-Identity-Provider mit explizitem Cutover (SEC-LOCAL-DASHBOARD-IDENTITY)](#lokaler-dashboard-identity-provider-mit-explizitem-cutover-sec-local-dashboard-identity) | Lokaler Dashboard-Identity-Provider mit explizitem Cutover | Lokale Menschen und Automation mit minimalen, expliziten Dashboard-Rechten authentisieren und jede Legacy-Migration fail-closed abschließen. | `experimental`. `shipped-legacy-migration-mode` enforced, `local-identity-after-explicit-cutover` disabled. |
| [Passive instanzgebundene Health-, Readiness- und Qualification-Projektion (OPS-HEALTH-READINESS-SEPARATION)](#passive-instanzgebundene-health--readiness--und-qualification-projektion-ops-health-readiness-separation) | Passive instanzgebundene Health-, Readiness- und Qualification-Projektion | Technische Gesundheit, zweckgebundene Betriebsbereitschaft und fachlich gebundene Qualification ohne neue Authority sichtbar trennen. | `experimental`. `dashboard-viewer-and-passive-health` enforced, `active-dashboard-self-check` enforced, `real-deployment-qualification` disabled. |
| [Dedizierter persönlicher Gitea-Publisher mit create-only Postcondition (OPS-GITEA-PUBLISHER-BOUNDARY)](#dedizierter-persönlicher-gitea-publisher-mit-create-only-postcondition-ops-gitea-publisher-boundary) | Dedizierter persönlicher Gitea-Publisher mit create-only Postcondition | Einen OCI-Release mit einer vom Runtime-SCM getrennten, providerbelegten Publishercredential des persönlichen Package-Owners create-only veröffentlichen. | `experimental`. `gitea-publisher-preflight` enforced, `create-only-oci-publish` enforced, `interrupted-oci-release-recovery` enforced, `runtime-scm-credential-fallback` disabled, `real-release-host-qualification` disabled. |
| [Taskbezogene Überqualifiziert-Klassifikation und optionaler Pareto-Kostenhinweis (ADVISORY-MODEL-COST-PARETO)](#taskbezogene-überqualifiziert-klassifikation-und-optionaler-pareto-kostenhinweis-advisory-model-cost-pareto) | Taskbezogene Überqualifiziert-Klassifikation und optionaler Pareto-Kostenhinweis | Eine belegbar über der expliziten Taskschwelle liegende Modellwahl informativ kennzeichnen und nur bei workloadneutral eindeutig niedrigeren vergleichbaren Preisen eine geeignete Alternative nennen. | `experimental`. `dashboard-model-quality` telemetry, `dashboard-model-cost-advisory` telemetry, `model-selection-and-routing` disabled, `real-price-benchmark-qualification` disabled. |
| [Revisionsgebundener Planning-Klärungsdialog (INPUT-BOUND-CLARIFICATION)](#revisionsgebundener-planning-klärungsdialog-input-bound-clarification) | Revisionsgebundener Planning-Klärungsdialog | Ausdrücklich offene oder widersprüchliche Issue-Anforderungen vor dem Planner begrenzt klären, ohne eine zweite Freigabeauthority einzuführen. | `implemented`. `explicit-issue-gap-with-finite-wait` enforced, `clear-issue` not_applicable. |
| [Versionierter öffentlicher Extension-Datenvertrag (EXT-PUBLIC-DATA-CONTRACT)](#versionierter-öffentlicher-extension-datenvertrag-ext-public-data-contract) | Versionierter öffentlicher Extension-Datenvertrag | Den ersten externen Documentation-Consumer über eine schmale gebundene Datengrenze anbinden, ohne fremden Code oder implizite Authority in den Core zu laden. | `implemented`. `shipped-default-or-optional-absent` disabled, `explicitly-enabled-compatible-consumer` advisory, `validated-documentation-publication` advisory. |
| [Operationenbezogene SCM-Berechtigungsdiagnose (OPS-SCM-PERMISSION-DIAGNOSTICS)](#operationenbezogene-scm-berechtigungsdiagnose-ops-scm-permission-diagnostics) | Operationenbezogene SCM-Berechtigungsdiagnose | Einzelzugriff, gezielte Operatorprüfung, bestehende API-Sperre und unbekannte Rechte unterscheiden, ohne Credentials oder Autorität zu verändern. | `implemented`. `scm-operation-diagnostics` advisory, `existing-gitea-mutation-guard` enforced. |
| [Passive Webhook-Diagnose ohne neue Startsperre (OPS-WEBHOOK-DIAGNOSTICS)](#passive-webhook-diagnose-ohne-neue-startsperre-ops-webhook-diagnostics) | Passive Webhook-Diagnose ohne neue Startsperre | Hookkonfiguration, Empfang, Signatur und nativen Zustellnachweis getrennt mit konkreter Abhilfe darstellen. | `implemented`. `webhook-diagnostics` advisory. |
| [Gemeinsame passive Betriebsdiagnose (OPS-SYSTEM-DIAGNOSTICS)](#gemeinsame-passive-betriebsdiagnose-ops-system-diagnostics) | Gemeinsame passive Betriebsdiagnose | Bestehende Fachbefunde mit Aktualität und konkreter Abhilfe zusammen darstellen, ohne neue Startauthority. | `implemented`. `system-diagnostics` advisory. |

## Verhalten und Nachweise im Detail

Beginnt die Untersuchung mit einem laufenden Auftrag, zuerst die Regelkennung aus dessen Befund übernehmen. Bei der zugehörigen Kontrolle den geprüften Gegenstand und die Bedingungen für ihre Wirkung lesen. Dann zurück zum Versuch wechseln. Welche Einstellung war dort aktiv? Welcher Befund ist für den tatsächlichen Stand aufgezeichnet? Erst dieser Vergleich erlaubt eine Aussage über die Entscheidung im Einzelfall.

<a id="input-context-selection"></a>

### Keyword-, Plan- und Symbol-basierte Kontextauswahl (INPUT-CONTEXT-SELECTION)

**Keyword-, Plan- und Symbol-basierte Kontextauswahl.** Der Context Builder wählt Skeleton-, Plan-, Keyword- und Symboltreffer mit festen Datei- und Zeilenlimits; er ist keine allgemeine Geheimnis- oder Berechtigungsgrenze.

**Bei fehlenden Daten oder Fehlern.** Nicht lesbare Dateien werden teilweise übersprungen; fehlender verwertbarer Kontext wird erst vom Context Validator blockiert.

**Aussage des Ergebnisses.** Context-Metadaten und Tests, keine attestierte Merge-Evidence. Worker-Level vor der Candidate-Erzeugung; nicht an den späteren EvaluationSubject gebunden.

Codefundstelle `build_full_context` (`samuel/slices/implementation/context_builder.py:780`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-context-selection--keyword--plan--und-symbol-basierte-kontextauswahl)

<a id="input-context-validation"></a>

### Pre-LLM Context-Größen- und Präsenzprüfung (INPUT-CONTEXT-VALIDATION)

**Pre-LLM Context-Größen- und Präsenzprüfung.** Prüft Titel, Bodylänge, vorhandene Kontextteile und eine zeichenbasierte Token-Schätzung mit festen Schwellwerten.

**Bei fehlenden Daten oder Fehlern.** Harte Findings brechen die Implementierungsrunde ab; Warnungen blockieren nicht.

**Aussage des Ergebnisses.** ContextValidation und WorkflowBlocked-Ereignisse. Worker-Level vor Candidate und EvaluationSubject.

Codefundstelle `validate_context` (`samuel/slices/implementation/context_validator.py:30`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-context-validation--pre-llm-context-größen--und-präsenzprüfung)

<a id="input-pii-sanitizer"></a>

### Konfigurierbarer PII-Prompt-Sanitizer (INPUT-PII-SANITIZER)

**Konfigurierbarer PII-Prompt-Sanitizer.** Die aktive LLM-Adapterkette ersetzt E-Mail, IP, Kreditkarte und Telefon nur bei aktivierter privacy.json-Konfiguration; System-/Assistant-Nachrichten und beliebige Secrets sind nicht umfasst.

**Bei fehlenden Daten oder Fehlern.** Fehlende Konfiguration bedeutet keinen PII-Sanitizer; unbekannte Muster werden übersprungen.

**Aussage des Ergebnisses.** Sanitizer-Testergebnisse; Redaktionsdetails werden nicht als Gate Receipt persistiert. LLM-Call-bezogen, nicht Candidate- oder Commit-gebunden.

Codefundstelle `SanitizingLLMAdapter` (`samuel/adapters/llm/sanitizer.py:12`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-pii-sanitizer--konfigurierbarer-pii-prompt-sanitizer)

<a id="input-prompt-guard-header"></a>

### Zentrale Prompt-Guard-Header der Worker-Slices (INPUT-PROMPT-GUARD-HEADER)

**Zentrale Prompt-Guard-Header der Worker-Slices.** Planning, Implementation, Healing und Review importieren dieselben zwei Marker aus der Core-Security-Policy; die Marker bleiben eine Prompt-Layer-Maßnahme und keine modellunabhängige Injection-Abwehr.

**Bei fehlenden Daten oder Fehlern.** Ein Konsistenztest schlägt fehl, wenn einer der vier Worker-Pfade eine abweichende Markerquelle verwendet; das Modell kann die Instruktionen dennoch missachten.

**Aussage des Ergebnisses.** Gemeinsamer-Objekt-/Prompt-Tests, keine unabhängige Enforcement-Evidence. Worker-Level je Prompt, nicht Commit-gebunden.

Codefundstelle `PROMPT_GUARD_MARKERS` (`samuel/core/security_policy.py:16`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-prompt-guard-header--zentrale-prompt-guard-header-der-worker-slices)

<a id="input-plan-validation"></a>

### Struktur- und Skeleton-basierte Planvalidierung (INPUT-PLAN-VALIDATION)

**Struktur- und Skeleton-basierte Planvalidierung.** Der konfigurierte SCM-Base-Ref wird vor dem Planning-LLM auf eine vollständige Commit-SHA aufgelöst und vom gemeinsamen Worktree-Manager als detached Remote-Snapshot materialisiert. Skeleton, relevante Dateien, Suche und Pre-Checks werden für jeden Command frisch daraus erzeugt. Struktur, AC-Anzahl/-Tags, Pfade und Skeleton-Bezug werden bewertet; eine im Snapshot noch nicht vorhandene, strukturiert gescopte Datei gilt als geplante Neuanlage statt als Skeleton-Widerspruch. Unter 0,5 wird sofort blockiert, unter 0,8 oder bei negativem Pre-Check folgt genau ein Retry mit den konkreten fehlgeschlagenen Score-Dimensionen und Validator-Warnungen. Der tatsächliche Retry wird erneut vollständig geprüft und nur bei unverändertem Source-/Scope-Contract, ohne Struktur-/Precheck-Regress und mit mindestens einer behobenen fehlgeschlagenen Dimension übernommen. Danach entsteht PlanValidated ausschließlich bei overall_pass=true. Zusätzlich bewahrt der Precheck ausdrücklich genannte vollständige TEST-Selektoren, blockiert beweisbare GREP/GREP:NOT-Teilstringwidersprüche und lehnt nicht vom Issue verlangte wörtliche Python-Signaturen als Verhaltensevidence ab. Paketplanner und Laufzeitprompt bevorzugen automatische Kriterien; MANUAL soll die konkrete menschliche Entscheidung und ihre Begründung nennen. Der bestehende Retry übernimmt diese Anleitung. Dies ist Guidance ohne zusätzliche semantische Prüfschranke oder automatische Umklassifizierung; bestehende Kriterien ohne Begründung bleiben formal gültig.

**Bei fehlenden Daten oder Fehlern.** Nicht auflösbarer oder commitloser Base-Ref, SCM-/Origin-Abweichung und fehlender Worktree blockieren vor dem LLM. Vorhandene Dateien ohne Skeleton-Bezug, ungescopte unbekannte Pfade und Neuanlagebehauptungen ohne gebundenes project_root bleiben fail-closed. Ein nach dem Retry negativer Pre-Check blockiert als complexity_split_recommended oder pre_check_failed; der isolierte Score kann diese Schranke nicht überstimmen. Heuristische Scores beweisen keine fachliche Korrektheit.

**Aussage des Ergebnisses.** PlanContextLoaded.source_snapshot, source-gebundener Plan-Kommentar, PlanValidated, PlanBlocked, PlanRetry und PlanRetryEvaluated. PlanningSourceSnapshot bindet Repository, Base-Ref, vollständige Base-SHA und Issue-Digest an den Acceptance-Contract; der spätere Candidate-Head ergänzt diese Identität im EvaluationSubject.

Codefundstelle `validate_plan` (`samuel/slices/planning/handler.py:565`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-plan-validation--struktur--und-skeleton-basierte-planvalidierung)

<a id="input-plan-precheck"></a>

### Plan-Pre-Check und Komplexitätssignal (INPUT-PLAN-PRECHECK)

**Plan-Pre-Check und Komplexitätssignal.** Kombiniert Struktur, Skeleton, AC-Dry-Run, Issue-Abdeckung und Komplexität. Der Skeleton-Abgleich verlangt für eine geplante Neuanlage sowohl Abwesenheit im gebundenen project_root als auch Autorisierung durch den strukturierten Scope. Der Scope-Creep-Guard behandelt bei einem gültigen Vertrag nur dessen FILE-Einträge als Mutationspfade; Prosa-, Negativ- und TEST-Referenzen erweitern keine Schreibautorität. Ein negativer erster Lauf führt zum einzigen Retry. Dessen Prompt enthält die konkreten Precheck-Scores, Mindestschwellen und Validator-Warnungen. Der zweite Lauf prüft immer die tatsächliche Retry-Antwort; PlanRetryEvaluated bindet Initial-/Retry-Scores, Adoption und deterministischen Auswahlgrund.

**Bei fehlenden Daten oder Fehlern.** Zusätzliche strukturierte FILE-Einträge ohne Issue-Verankerung blockieren bei aktivem scope_guard. Fehlt ein gültiger FILE-Scope, bleibt die konservative Freitext-Pfaderkennung aktiv. split_recommended blockiert nach dem Retry mit eigenem Grund; jeder andere negative Pre-Check blockiert als pre_check_failed. PlanValidated wird dann nicht publiziert. Ausdrücklich offene Anforderungen werden vor diesem Pfad durch den gebundenen Klärungsdialog behandelt; ein negativer erzeugter Plan bleibt terminal und wird nicht durch freie LLM-Annahmen repariert.

**Aussage des Ergebnisses.** PlanPreCheckCompleted, PlanRetryEvaluated und PlanComplexityWarn. Planungsphase; kein Candidate und keine commitgebundene Evidence.

Codefundstelle `_run_plan_pre_check` (`samuel/slices/planning/handler.py:1288`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-plan-precheck--plan-pre-check-und-komplexitätssignal)

<a id="exec-patch-apply"></a>

### Strukturierter Patch-Parser und dateitypbezogener Applier (EXEC-PATCH-APPLY)

**Strukturierter Patch-Parser und dateitypbezogener Applier.** Verarbeitet strukturierte oder textuelle REPLACE-LINES-, SEARCH/REPLACE- und WRITE-Patches. Line-Patches berechnen partielle Kandidaten schreibfrei; alle Python-Operationen einschließlich des normalisierten vollständigen WRITE validieren vor Verzeichnisanlage und sichtbarem Write per AST. JSON SEARCH/REPLACE und REPLACE-LINES validieren den vollständigen Kandidaten mit json.loads vor dem Write; JSON-WRITE validiert ebenfalls zuerst. Andere Dateitypen werden mechanisch geschrieben.

**Bei fehlenden Daten oder Fehlern.** Nicht passende Suche, ungültiger Bereich oder fachlicher Python-/JSON-Fehler meldet False ohne sichtbare Mutation; der Retry liest den letzten gültigen Stand. Ein vorsorglicher Loop-Snapshot wird nur bei nachgewiesener Unverändertheit freigegeben, damit terminaler Rollback keine Metadaten neu schreibt. I/O-Fehler während eines begonnenen Writes propagieren als Exception in die Loop-Transaktion. Eine nicht truncierte Antwort ohne parsbaren Patch blockiert als no_parseable_patches.

**Aussage des Ergebnisses.** CodeGenerated oder WorkflowBlocked mit maschinenlesbarem Grund sowie Candidate-, Metadaten-, Retry-, Handler-, Parser- und Applier-Tests. Worker-Arbeitsbaum vor Candidate; EvaluationSubject entsteht später.

Codefundstelle `parse_patches` (`samuel/slices/implementation/patch_parser.py:99`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-patch-apply--strukturierter-patch-parser-und-dateitypbezogener-applier)

<a id="exec-implementation-workspace-transaction"></a>

### Atomarer Workspace des Implementation-LLM-Loops (EXEC-IMPLEMENTATION-WORKSPACE-TRANSACTION)

**Atomarer Workspace des Implementation-LLM-Loops.** Der Referenz-Worker erfasst vor dem ersten Schreibversuch je Zielpfad Inhalt, Existenz und Dateimodus. Einen nur vorsorglich erfassten Pfad gibt er nach einer fachlichen Patchablehnung ausschließlich dann frei, wenn Existenz, Bytes und Modus nachweislich unverändert sind; dadurch schreibt ein terminaler Rollback dessen Metadaten nicht neu. Nur success=true übernimmt die übrigen Loop-Patches; Tokenlimit, No-Patch, No-Progress, Partial-Failure und Exceptions restaurieren alle weiterhin berührten Pfade ohne Git-Reset und entfernen neu erzeugte, danach leere Verzeichnisse.

**Bei fehlenden Daten oder Fehlern.** Ein unvollständiger Restore wird als workspace_rollback_failed mit erhaltenem trigger_reason und inhaltsfreien Anzahlen blockiert. Ein harter Prozessabbruch kann die In-Memory-Transaktion nicht ausführen.

**Aussage des Ergebnisses.** Rollback-Resultat, patches_rolled_back, TokenLimitHit und WorkflowBlocked sowie Transaktions-, Unverändertheits-, Loop-, Handler- und Integrationstests. Prozesslokaler Worker-Arbeitsbaum vom Zustand vor dem LLM-Loop bis zu dessen Rückgabewert; noch kein EvaluationSubject und keine restart-persistente Bindung.

Codefundstelle `WorkspaceTransaction` (`samuel/slices/implementation/workspace_transaction.py:26`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-implementation-workspace-transaction--atomarer-workspace-des-implementation-llm-loops)

<a id="sec-implementation-patch-target-boundary"></a>

### Projektwurzel- und Git-Control-Plane-gebundene Patchziele (SEC-IMPLEMENTATION-PATCH-TARGET-BOUNDARY)

**Projektwurzel- und Git-Control-Plane-gebundene Patchziele.** Der Referenz-Worker validiert alle Patchziele einer Modellantwort vor dem ersten Apply. Er akzeptiert nur normalisierte relative POSIX-Pfade, löst Projektwurzel und Ziel kanonisch auf und reicht den kanonischen internen Pfad an Transaktion, Applier, Resultat und Git-Staging weiter. Absolute POSIX-/Windows-/Drive-/UNC-Pfade, Backslashes, Steuerzeichen, .. und externe Symlink-Ziele werden abgelehnt. Jeder .git-Bestandteil ist reserviert; ein read-only Core-Git-Aufruf ermittelt einmal pro Loop zusätzlich die effektiven absoluten Git-/Common-/Index-/Object-Pfade für linked/separate Git-Dirs und wirksame GIT_*-Overrides.

**Bei fehlenden Daten oder Fehlern.** Ein einziges unzulässiges Ziel blockiert die vollständige Antwort und den Loop als unsafe_patch_target vor dem ersten Apply. Frühere Loop-Runden werden über die Workspace-Transaktion restauriert; Resultat und WorkflowBlocked enthalten nur begrenzte Reason-Codes, Anzahlen und inhaltsfreie Rollback-Evidence.

**Aussage des Ergebnisses.** unsafe_patch_target mit rejection_codes/rejected_patch_count, WorkflowBlocked und Resolver-, Text-/Structured-Loop-, Symlink-, Rollback-, Git-Discovery-, Git-Metadaten- und Handlertests. Kanonisch auf den lokalen project_root des Referenz-Workers gebunden, vor Candidate-Commit und EvaluationSubject.

Codefundstelle `resolve_patch_target` (`samuel/slices/implementation/patch_targets.py:17`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-implementation-patch-target-boundary--projektwurzel--und-git-control-plane-gebundene-patchziele)

<a id="exec-token-output-budget"></a>

### Provider- und taskbezogenes LLM-Ausgabebudget (EXEC-TOKEN-OUTPUT-BUDGET)

**Provider- und taskbezogenes LLM-Ausgabebudget.** TokenBudgetLLMAdapter setzt max_tokens und optional OpenRouter-Reasoning-Reserve pro physischem Call. Der OpenAI-kompatible Adapter bewahrt einen expliziten Truncation-Grund und reale Usage auch bei leerem sichtbarem Content, damit die aufrufenden Slices fail-closed unterscheiden können. Der davon getrennte kumulative Workflowvertrag wird durch AUTH-WORKFLOW-TOKEN-BUDGET durchgesetzt.

**Bei fehlenden Daten oder Fehlern.** Leerer Content ohne expliziten Truncation-Grund bleibt malformed. Eine erkannte Truncation erhöht weder die Call-Grenze noch startet sie einen versteckten Retry.

**Aussage des Ergebnisses.** LLMCallCompleted-Metrik, Adaptertests und korrelierter Planning-Tokenlimit-Integrationstest. LLM-Call-bezogen, nicht Candidate-gebunden.

Codefundstelle `TokenBudgetLLMAdapter` (`samuel/adapters/llm/token_budget.py:10`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-token-output-budget--provider--und-taskbezogenes-llm-ausgabebudget)

<a id="auth-workflow-token-budget"></a>

### Persistente kumulative Tokenzulassung je Workflowauftrag (AUTH-WORKFLOW-TOKEN-BUDGET)

**Persistente kumulative Tokenzulassung je Workflowauftrag.** Planning persistiert vor dem ersten LLM-Call eine Zulassung, die Repository, Issue, akzeptierte Invocation, Source-Snapshot und Workflow-/Budgetpolicy bindet. Der exakte Planvertrag samt Plan-Kommentar-ID wird nach dem sichtbaren Plan an dieselbe Zulassung gebunden; Watch und Webhook lösen Approval nur mit diesem Planbinding aus. Jeder physische Providerattempt reserviert atomar einen konservativen UTF-8-/Framing-Eingabebound plus den providerseitig erzwungenen max_tokens-Ausgabebound. Gemeldete Usage rechnet die Reservation auf tatsächliche Tokens ab; Retry und Fallback reservieren erneut innerhalb derselben logischen Call-ID. Resume-Checkpoints tragen die Zulassungsidentität weiter. Ein budgetgeschützter CreatePR-/Review-Wiedereintritt rekonstruiert dieselbe Zulassung ausschließlich aus dem exakten Repository-, Issue-, Planvertrag- und Plan-Kommentar-Binding; eine mitgegebene fremde Zulassung blockiert vor PR und Provider.

**Bei fehlenden Daten oder Fehlern.** Fehlende oder fremde Zulassung, fehlender positiver Ausgabebound und ein ausgeschöpftes Budget blockieren vor dem Provider. Timeout, verlorene Antwort, ungemeldete Usage oder Usage oberhalb des Bounds halten die vollständige Reservation. Eine fehlgeschlagene Settlement-Persistierung blockiert die Antwortweitergabe; Reserved bleibt dadurch konservativ wirksam.

**Aussage des Ergebnisses.** SQLite-Schema v9 mit workflow_budget_admissions und llm_budget_attempts; authority.v2-gebundene WorkflowBudgetAdmitted-, LLMBudgetAttemptReserved/-Settled- und LLMBudgetBlocked-Ereignisse; payloadfreie State-Zähler sowie Dashboard-/Audit-Projektion. workflow-budget.v1 bindet Repository, Issue, Invocation-Digest, Source-Digest und Policy-Digest; correlation_id ist Telemetrie und keine Authority. Der später gebundene Acceptance-Contract samt Plan-Kommentar-ID identifiziert die Zulassung für Polling, Webhook, Resume und denselben Candidate wiederaufnehmende PR-/Review-Auswertung.

Codefundstelle `WorkflowTokenBudgetLLMAdapter` (`samuel/adapters/llm/workflow_budget.py:94`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#auth-workflow-token-budget--persistente-kumulative-tokenzulassung-je-workflowauftrag)

<a id="exec-llm-retry"></a>

### Konfigurierter Retry für transiente Providerfehler (EXEC-LLM-RETRY)

**Konfigurierter Retry für transiente Providerfehler.** OpenAI-kompatible sowie native Claude-, Gemini- und Ollama-Adapter validieren ihre jeweiligen offiziellen Error-/Content-Schemata und normalisieren Provider-, HTTP-, Transport-, Block- und Malformed-Antworten ohne Raw-Payload in den bestehenden Core-Vertrag ProviderUnavailable. Beim OpenAI-kompatiblen Format wird leerer Content nur mit einem expliziten Truncation-Grund als unvollständige LLMResponse weitergegeben; sonst bleibt er malformed. Gemini überträgt den API-Key im x-goog-api-key-Header statt in der URL. RetryLLMAdapter wiederholt nur explizit transiente Fehler mit exponentiellem Backoff und konfigurierter Versuchszahl. Planning publiziert nach einem terminalen typisierten Fehler korreliert LLMUnavailable und PlanBlocked.

**Bei fehlenden Daten oder Fehlern.** Malformed-/nicht-transiente Fehler werden sofort, ausgeschöpfte transiente Fehler nach dem letzten Versuch als typisierter Fehler weitergegeben. Explizite Truncation nutzt den vorhandenen Tokenlimitpfad, löst keinen versteckten Retry aus und erhält im Planning-Kommentar eine eigene Abhilfe zu Ausgabetokenbudget sowie Modell-/Prompt-Eignung statt einer falschen Issue-Unschärfe. Planning blockiert; andere aufrufende Slices müssen die Exception weiterhin selbst fachlich zuordnen.

**Aussage des Ergebnisses.** Warnlogs, korreliertes LLMUnavailable/PlanBlocked sowie TokenLimitHit/PlanBlocked im Planningpfad und Adapter-/Planningtests. Reale isolierte D0-Evidence belegt Ollama positiv mit LLMCallCompleted, echten Tokenwerten, stop_reason=stop und PlanValidated sowie negativ nach zwei Retries mit LLMUnavailable/PlanBlocked, ohne LLMCallCompleted oder Fallback. Der Plan-/Acceptance-Score 100 ist kein Modellqualitätswert; der reale a15-Dashboard-Quality-Pfad kennzeichnet das 3B-Modell separat als below_min ohne gebundenen Modellqualitätsscore oder EWMA. Claude und Gemini bleiben providergetreue Fixture-Evidence; kein eigener attestierter Receipt. LLM-Call-bezogen, nicht Candidate-gebunden.

Codefundstelle `RetryLLMAdapter` (`samuel/adapters/llm/retry.py:40`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-llm-retry--konfigurierter-retry-für-transiente-providerfehler)

<a id="exec-llm-fallback"></a>

### Geordneter LLM-Provider-Fallback (EXEC-LLM-FALLBACK)

**Geordneter LLM-Provider-Fallback.** FallbackLLMAdapter versucht Provider in Reihenfolge und publiziert beim Wechsel ProviderFallbackUsed; ein erfolgreicher Primary ruft keinen Fallback auf.

**Bei fehlenden Daten oder Fehlern.** Wenn alle Provider fehlschlagen, wird der letzte Fehler weitergeworfen.

**Aussage des Ergebnisses.** ProviderFallbackUsed und Tests. LLM-Call-bezogen; Providerwechsel ist nicht Candidate-gebunden.

Codefundstelle `FallbackLLMAdapter` (`samuel/adapters/llm/fallback.py:23`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-llm-fallback--geordneter-llm-provider-fallback)

<a id="exec-circuit-breaker"></a>

### LLM-Provider Circuit Breaker (EXEC-CIRCUIT-BREAKER)

**LLM-Provider Circuit Breaker.** Die aktive LLM-Kette öffnet nach konfigurierbarer Fehlerzahl und erlaubt nach Cooldown einen Half-Open-Versuch.

**Bei fehlenden Daten oder Fehlern.** Offener Circuit wirft ProviderUnavailable; Zustand ist pro Prozess und nicht persistent.

**Aussage des Ergebnisses.** ProviderCircuitOpen und Adaptertests. Provider-/Prozesszustand, nicht Commit-gebunden.

Codefundstelle `CircuitBreakerAdapter` (`samuel/adapters/llm/circuit_breaker.py:19`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#exec-circuit-breaker--llm-provider-circuit-breaker)

<a id="evid-dead-letter-queue"></a>

### Persistente Dead-Letter-Queue für Event-Subscriberfehler (EVID-DEAD-LETTER-QUEUE)

**Persistente Dead-Letter-Queue für Event-Subscriberfehler.** Bus.publish isoliert Subscriberfehler und schreibt pro fehlgeschlagenem Handler einen JSONL-Eintrag; Commands werden nicht auf diesem Pfad erfasst.

**Bei fehlenden Daten oder Fehlern.** DLQ-Schreibfehler werden geloggt und nicht an den Workflow propagiert; Replay ist eine manuelle CLI-Aktion.

**Aussage des Ergebnisses.** data_dir/dlq.jsonl und CLI list/replay. Nur Payload und Correlation-ID des Events; keine generelle EvaluationSubject-Bindung.

Codefundstelle `DeadLetterQueue` (`samuel/core/bus.py:62`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-dead-letter-queue--persistente-dead-letter-queue-für-event-subscriberfehler)

<a id="evid-sequence-tracker"></a>

### Event-Sequenztracking mit expliziter Validierungsfunktion (EVID-SEQUENCE-TRACKER)

**Event-Sequenztracking mit expliziter Validierungsfunktion.** Bootstrap zeichnet alle Bus-Events auf. `validate_sequence` kann warn/block/off auswerten, wird von ausgelieferten Workflows aber nicht aufgerufen.

**Bei fehlenden Daten oder Fehlern.** Ohne expliziten Aufruf entsteht keine Sequenzentscheidung; im warn-Modus publiziert eine Abweichung kein Blockerevent.

**Aussage des Ergebnisses.** In-Memory-Log, optionale Patterndatei und bei explizitem block-Aufruf SequenceViolation. Prozesslokale Eventfolge, nicht Candidate-/Contract-gebunden.

Codefundstelle `SequenceHandler` (`samuel/slices/sequence/handler.py:14`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-sequence-tracker--event-sequenztracking-mit-expliziter-validierungsfunktion)

<a id="mw-idempotency"></a>

### Bus-Idempotenz-Deduplizierung (MW-IDEMPOTENCY)

**Bus-Idempotenz-Deduplizierung.** Erste erfolgreiche Verarbeitung speichert den Key; Meldungen ohne Key werden nicht dedupliziert.

**Bei fehlenden Daten oder Fehlern.** Persistenzfehler werden geloggt, die In-Memory-Wirkung bleibt pro Prozess.

**Aussage des Ergebnisses.** Logeintrag und Storezustand. Message-Key, nicht EvaluationSubject.

Codefundstelle `class IdempotencyMiddleware` (`samuel/core/bus.py:375`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#mw-idempotency--bus-idempotenz-deduplizierung)

<a id="mw-audit"></a>

### Bus-AuditMiddleware (MW-AUDIT)

**Bus-AuditMiddleware.** Erfasst Bus-Commands/Events; direkte Funktionen, subprocess-Aktionen und reine Logs sind nicht automatisch vollständig enthalten.

**Bei fehlenden Daten oder Fehlern.** Sinkfehler werden abgefangen; Async-Sink besitzt JSONL-Fallback, aber Vollständigkeit ist nicht attestiert.

**Aussage des Ergebnisses.** JSONL/SARIF je Sink-Konfiguration. Subject wird nur erhalten, wenn die Message-Payload ihn trägt.

Codefundstelle `class AuditMiddleware` (`samuel/core/bus.py:437`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#mw-audit--bus-auditmiddleware)

<a id="mw-error"></a>

### Bus-Exception-zu-WorkflowAborted-Abbildung (MW-ERROR)

**Bus-Exception-zu-WorkflowAborted-Abbildung.** Fängt Exceptions innerhalb der Bus-Middlewarekette. Erwartete AgentAbort-Ausgänge werden als WorkflowAborted abgebildet; unerwartete Command-Exceptions erzeugen zusätzlich genau eine inhaltlich begrenzte DiagnosticRaised mit derselben Issue-/Workflow-Korrelation. Für Commands entsteht außerdem ein false-y, typisierter HandledCommandFailure, der sich eindeutig von einer legitimen Handler-Rückgabe None unterscheidet. Der synchrone REST-Adapter bildet nur diesen Wert auf ein redigiertes RFC-9457-Problem ab: 404 für ein fehlendes Ziel, 409 für Workflowabbruch und 500 für interne Fehler. Spätere asynchrone Ausgänge verändern eine bereits erteilte 202-Annahme nicht; außerhalb des Bus gestartete Arbeit ist nicht umfasst.

**Bei fehlenden Daten oder Fehlern.** Der Fehler wird nicht als erfolgreicher Command auditiert oder gezählt. Diagnose, terminaler Abbruch, Command-Audit und synchrone Problemantwort verwenden dieselbe Korrelation und einen begrenzten Reason-Code. Sie enthalten weder Exceptiontext noch Secrets oder SCM-/Providerpayload; ein Fehler der Diagnosepublikation verdeckt weder den nachfolgenden WorkflowAborted-Versuch noch die autoritative Fehlerantwort.

**Aussage des Ergebnisses.** DiagnosticRaised, WorkflowAborted, fehlerklassifizierter Command-Audit und bei synchronem REST-Aufruf Problemantwort mit gemeinsamer Korrelation. Correlation, nicht zwingend EvaluationSubject.

Codefundstelle `class ErrorMiddleware` (`samuel/core/bus.py:471`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#mw-error--bus-exception-zu-workflowaborted-abbildung)

<a id="mw-metrics"></a>

### Bus-Laufzeitmetriken (MW-METRICS)

**Bus-Laufzeitmetriken.** Erzeugt Prozessmetriken und zählt auch einen durch eine innere ErrorMiddleware typisiert behandelten Commandausgang als Fehler statt als Erfolg; trifft keine Freigabeentscheidung.

**Bei fehlenden Daten oder Fehlern.** Metrikausfall blockiert den Workflow nicht.

**Aussage des Ergebnisses.** In-Memory/Exporter-Metriken. Keine garantierte Subject-Bindung.

Codefundstelle `class MetricsMiddleware` (`samuel/core/bus.py:609`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#mw-metrics--bus-laufzeitmetriken)

<a id="sec-prompt-injection-signal"></a>

### Normalisiertes Prompt-Injection-Risikosignal (SEC-PROMPT-INJECTION-SIGNAL)

**Normalisiertes Prompt-Injection-Risikosignal.** Neun Phrasen-/Rollenmuster prüfen nach NFKC, Casefold, Entfernung von Formatzeichen und begrenztem ASCII-Confusable-Skeleton jeden Prompt von Planning, Implementation, Healing und Review; Treffer bleiben gemäß E7 advisory.

**Bei fehlenden Daten oder Fehlern.** Ein Treffer blockiert nicht allein; ein Analyzer-Fehler wird gewarnt und stoppt den Worker-Pfad nicht. Deterministische Artefaktverstöße werden separat blockiert.

**Aussage des Ergebnisses.** PromptInjectionRiskDetected mit Input-Quelle, Indikator-IDs, disposition=advisory, OWASP- und AI-Act-Zuordnung; kein roher Prompt im Event. Issue-, Input-Quellen- und Correlation-ID vor oder während Candidate-Erzeugung; kein EvaluationSubject und keine Merge-Evidence behauptet.

Codefundstelle `SecurityHandler.check_prompt_injection` (`samuel/slices/security/handler.py:68`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-prompt-injection-signal--normalisiertes-prompt-injection-risikosignal)

<a id="sec-command-safety"></a>

### Aktionsnahe destruktive Core-Git-Policy (SEC-COMMAND-SAFETY)

**Aktionsnahe destruktive Core-Git-Policy.** samuel.core.git prüft das tokenisierte Argument-Array unmittelbar vor subprocess.run und lehnt git push --force, git push -f sowie git reset --hard ab; die Security-Diagnose delegiert an dieselbe Git-Policy.

**Bei fehlenden Daten oder Fehlern.** Ein Treffer startet keinen Subprozess und liefert einen expliziten Fehler. Andere subprocess-Aufrufer und destruktive Operationen außerhalb von samuel.core.git sind nicht umfasst.

**Aussage des Ergebnisses.** Fehlerergebnis und Logeintrag; Tests beweisen, dass subprocess.run nicht aufgerufen wird. Aktionsgebunden, nicht Candidate- oder Contract-gebunden.

Codefundstelle `_run` (`samuel/core/git.py:201`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-command-safety--aktionsnahe-destruktive-core-git-policy)

<a id="qual-local-evidence"></a>

### Self-Workflow lokaler Quality-Preflight (QUAL-LOCAL-EVIDENCE)

**Self-Workflow lokaler Quality-Preflight.** Nur self.json ruft RunQuality auf; andere ausgelieferte Workflows überspringen ihn. config/hooks.json::quality_checks.extensions wird strikt validiert und wirksam ausgewertet; Ergebnisse unterscheiden passed, failed und not_applicable.

**Bei fehlenden Daten oder Fehlern.** Im Self-Workflow blockiert QualityFailed den direkten Folgeschritt; in anderen Workflows ist die Kontrolle nicht im Pfad.

**Aussage des Ergebnisses.** QualityPassed/QualityFailed mit Statussummen, ausdrücklich ohne commitgebundenen Receipt. Working-Tree-Dateien vor EvaluationSubject, keine Head-/Tool-Digest-Evidence.

Codefundstelle `QualityHandler.handle` (`samuel/slices/quality/handler.py:26`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#qual-local-evidence--self-workflow-lokaler-quality-preflight)

<a id="proc-acceptance-contract"></a>

### Freigegebener strukturierter Acceptance Contract (PROC-ACCEPTANCE-CONTRACT)

**Freigegebener strukturierter Acceptance Contract.** Der vorhandene Plan wird deterministisch als Contract-Schema v2 mit Revision, Scope-Schema v1, inhaltsbasierten stabilen Kriteriums-IDs, automatic/manual-Modus und Approval-Receipt strukturiert. Neue SCM-gebundene Pläne führen zusätzlich den systemerzeugten PlanningSourceSnapshot im selben Contract; Checkboxzustände sind keine Vertragsdaten. TEST akzeptiert vor PlanPosted dieselbe sichere logische Testnamen-/Pytest-Node-ID-Grammatik wie Gate 11. Ein formal ungültiger Erstentwurf besitzt keine Authority und darf genau den vorhandenen Planning-Retry mit Parserdiagnose verbrauchen; dessen Entwurf wird unabhängig von einer Score-Steigerung erneut kanonisch geparst.

**Bei fehlenden Daten oder Fehlern.** Ein nach dem einzigen Retry weiterhin ungültiger Vertrag wird als letzter nicht autoritativer Entwurf sichtbar blockiert; nach verbrauchtem Contract-Retry löst auch ein Pre-Check-Fehler keinen zweiten LLM-Aufruf aus. Fehlender/leerer/doppelter Vertrag, selbstdeklarierter Planning-Snapshot, ungebundene Freigabe, ein vom Verifier nicht ausführbarer TEST-Selektor oder Abweichung zu Contract, Repository, Issue, Base, Head oder Policy blockiert vor Implementation beziehungsweise Gate 11. TEST wird weder still umgeschrieben noch auf Full-Suite oder einen anderen Runner umgeleitet.

**Aussage des Ergebnisses.** AcceptanceContract und AcceptanceEvidence werden in GateEvaluationCompleted, GatesPassed und PRCreated mitgeführt. Contract-Hash bindet den PlanningSourceSnapshot und ist Bestandteil desselben EvaluationSubject wie Base, Head und Policy.

Codefundstelle `PRGatesHandler._resolve_subject` (`samuel/slices/pr_gates/handler.py:354`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-acceptance-contract--freigegebener-strukturierter-acceptance-contract)

<a id="proc-evaluation-subject"></a>

### Unveränderlicher Candidate-Prüfgegenstand (PROC-EVALUATION-SUBJECT)

**Unveränderlicher Candidate-Prüfgegenstand.** EvaluationSubject ist frozen; Diff und changed_files stammen aus exakt Base...Head und Überschreitung blockiert ohne Teilbewertung.

**Bei fehlenden Daten oder Fehlern.** Fehlende/ungültige Revision, Vergleichsfehler, Widerspruch oder Größenlimit ergibt not_evaluated und keinen Gate-Erfolg.

**Aussage des Ergebnisses.** GateEvaluationCompleted und jedes GateResult tragen den vollständigen Subject. Ist selbst die gemeinsame Subject-Identität.

Codefundstelle `EvaluationSubject` (`samuel/core/evaluation_subject.py:115`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-evaluation-subject--unveränderlicher-candidate-prüfgegenstand)

<a id="proc-passive-candidate-submission"></a>

### Passive Prüfung eines bestehenden Git-Candidates (PROC-PASSIVE-CANDIDATE-SUBMISSION)

**Passive Prüfung eines bestehenden Git-Candidates.** SubmitCandidate akzeptiert ausschließlich Issue-Zuordnung und vollständigen Head-SHA. Der Handler rekonstruiert aktiven Plan, Plan-Kommentar-ID, menschliche Approvalquelle, PlanningSourceSnapshot, Contract und wirksame Policy aus SCM und Control Plane, bindet Repository/Base/Head und führt die bestehenden prozessfreien Preflight-Gates aus. Eine exakte bereits persistierte bound_acceptance_evidence kann passiv abschließen; ohne sie bleibt der Lauf bis zum Provideranschluss #679 CandidateVerificationPending. Wiederholung erzeugt denselben submission_key und keinen Providerauftrag.

**Bei fehlenden Daten oder Fehlern.** Fehlende Zuordnung, unvollständiger oder abweichender Head, fremdes Repository, geschlossener Gegenstand, fehlender/alter Plan oder Approval, Issue-/Base-Drift, ungültige Evidence und Required-Fehler werden begründet abgelehnt oder terminal negativ abgeschlossen. Pending ist weder Erfolg noch terminaler Fehler. Kein Pfad erzeugt PR, Implement, Healing, Claim oder Labelmutation.

**Aussage des Ergebnisses.** CandidateVerificationPending, CandidateEvaluationCompleted, CandidateEvaluationFailed oder CandidateSubmissionRejected mit submission_key, begrenztem Grund und mutation_authority=none; Dashboard und Run-Projektion unterscheiden pending, evaluated und blocked. PlanningSourceSnapshot bindet Repository, Base und Issue-Digest; EvaluationSubject ergänzt vollständigen Head, Contract und wirksame Policy. Die Approvalquelle und Plan-Kommentar-ID werden zusätzlich im Submission-Ereignis geführt.

Codefundstelle `PRGatesHandler.handle_candidate` (`samuel/slices/pr_gates/handler.py:907`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-passive-candidate-submission--passive-prüfung-eines-bestehenden-git-candidates)

<a id="proc-bound-execution-provider"></a>

### Gebundene externe Candidate-Verifikation (PROC-BOUND-EXECUTION-PROVIDER)

**Gebundene externe Candidate-Verifikation.** Nach allen lokalen prozessfreien Required-Preflights persistiert der Coordinator einen versionierten Verification Request, Dispatch-Intent und Resume-Checkpoint vor dem einmaligen Gitea-Dispatch. Request und Evidence binden Planinstanz, Approvalquelle, Repository/Base/Head, Contract, Policy, Kriterien, Providerprofil, Nonce, Run/Attempt, Workflow-, Tool- und Environment-Digest, Issuer, Freshness und Integrität. Unbekannter POST-Ausgang wird ohne zweiten POST gegen denselben Request reconciliert. Vor Required-Verwendung werden aktiver Plan, aktuelle Approvalquelle, Subject und Policy erneut aus SCM und Control Plane gelesen. Passive Nutzung bleibt mutationsfrei; der autorisierte Referenz-Worker kann erst nach gültiger kriteriumsweiser Evidence Gate 11, bestehendes genau-ein-Fehler-Healing und PR fortsetzen. Provider-Resume setzt bei Evidence/CreatePR fort und sendet nie Implement.

**Bei fehlenden Daten oder Fehlern.** Preflightfehler dispatchen nicht. Fehlende oder mehrdeutige Runzuordnung, falscher Request/Subject/Attempt, unerwarteter Workflow/Tool/Environment/Issuer, manipulierte, stale oder replayte Evidence sowie Authoritydrift blockieren fail-closed. Provider-Trust- und Infrastrukturfehler publizieren keine GateEvaluationCompleted-Mutationsauthority und sind nicht healbar. Ein bestätigter Dispatch ist kein Verifikationserfolg. Es gibt keinen blinden POST-Retry und keinen automatischen lokalen Fallback.

**Aussage des Ergebnisses.** ProviderVerificationRequested/Pending/Blocked, ProviderGateEvaluationCompleted beziehungsweise der normale gebundene GateEvaluationCompleted-Pfad führen Request-Key, Profil und optional Run/Attempt; Authority-, Intent- und Checkpointrecords sichern Recovery. Dashboard und Audit projizieren begrenzte Identitäten und Gründe ohne Credentials oder Candidateinhalt. VerificationRequest und ProviderEvidence tragen denselben vollständigen EvaluationSubject; Request-Key bindet zusätzlich genaue Authority, Kriterien, wirksame Policy, Profil, Nonce, Zeitpunkt und Consumerrolle. Run/Attempt bleiben von Request und Observation getrennt.

Codefundstelle `ProviderVerificationCoordinator` (`samuel/slices/provider_verification/coordinator.py:76`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-bound-execution-provider--gebundene-externe-candidate-verifikation)

<a id="proc-pr-head-revalidation"></a>

### PR-Head-Revalidierung vor Evidence und Auto-Merge (PROC-PR-HEAD-REVALIDATION)

**PR-Head-Revalidierung vor Evidence und Auto-Merge.** Vergleicht PR Base/Head nach Erstellung und nach einem gebundenen strukturierten Review-Pass erneut unmittelbar vor dem optionalen internen Auto-Merge.

**Bei fehlenden Daten oder Fehlern.** Abweichung oder nicht lesbare Revision blockiert fail-closed; Auto-Merge bleibt zusätzlich ohne explizite Deploymentqualification der nativen Expected-Head-Bedingung manuell.

**Aussage des Ergebnisses.** EvaluationSubjectInvalidated widerruft Dashboard-/Label-Erfolg. Exakter EvaluationSubject.

Codefundstelle `ReviewHandler._auto_merge` (`samuel/slices/review/handler.py:713`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-pr-head-revalidation--pr-head-revalidierung-vor-evidence-und-auto-merge)

<a id="proc-bound-review-merge"></a>

### Strukturierter Reviewentscheid und erwarteter-Head-Merge (PROC-BOUND-REVIEW-MERGE)

**Strukturierter Reviewentscheid und erwarteter-Head-Merge.** Der Reviewhandler akzeptiert genau ein geschlossenes JSON-Schema mit pass, block oder indeterminate und Findings. Der Providervertrag überträgt den vollständigen lokalen EvaluationSubject nur als kanonischen SHA-256-Digest; dadurch bleiben Repositoryadressen aus der Provider-Nutzlast, während der lokale ReviewDecision weiterhin den vollständigen Subject trägt. Der Reviewhandler redigiert den tatsächlich gesendeten Prompt mit der effektiven Privacyregel, bevor er dessen bindenden Promptdigest berechnet; die nachgelagerte Adapterredaktion ist idempotent. Prosa, Transporterfolg oder Bindungsdrift ergeben keinen Pass. auto_merge_pr ist default-off und läuft erst nach dem Review; vor Wirkung werden aktiver Plan, unveränderte menschliche Approval-Evidence, Required-Gateresultate und PR-Revision erneut gelesen. Zusätzlich muss expected_head_merge_qualified für die konkrete Installation gesetzt sein. Der Gitea-Adapter sendet head_commit_id. Ein an Subject und Review-Digest gebundener merge_pr-Intent wird nach der Wirkung gegen PR-Mergedstatus und Revision reconciliert; doppelte Zustellung und Restart wiederholen den Merge nicht.

**Bei fehlenden Daten oder Fehlern.** Fehlendes oder ungültiges Schema, block/indeterminate, Approval-/Gate-/Subjectdrift sowie fehlende oder nicht qualifizierte erwartete-Head-Fähigkeit blockieren beziehungsweise bleiben manuell. Ein unbekannter Mergeausgang bleibt unresolved und MergeOutcomeUnknown; spätere Reconciliation liest die reale SCM-Postcondition, ohne Raceloop oder unsicheren Fallback.

**Aussage des Ergebnisses.** ReviewCompleted, ReviewBlocked, MergeOutcomeUnknown und PRMerged tragen Korrelation, Issue, PR und begrenzte Bindungs-/Grunddaten; Dashboard und Audit verwenden dieselben Events. ReviewDecision bindet den vollständigen lokalen EvaluationSubject über dessen kanonischen SHA-256-Digest sowie Diff-SHA-256, Policy-Version/-Digest, Toolvertrag und den Digest des tatsächlich privacy-redigierten Providerprompts; der Mergeintent bindet PR, erwarteten Head und Review-Digest.

Codefundstelle `ReviewHandler.handle` (`samuel/slices/review/handler.py:864`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-bound-review-merge--strukturierter-reviewentscheid-und-erwarteter-head-merge)

<a id="proc-human-plan-approval"></a>

### Workflowabhängige menschliche Planfreigabe (PROC-HUMAN-PLAN-APPROVAL)

**Workflowabhängige menschliche Planfreigabe.** Der ausgewählte Acceptance-/Scope-Contract wird vor jedem SCM-Kommentar geparst. Neu erzeugte Pläne benötigen genau einen strukturierten Scope; historische scope-lose Contracts bleiben nur als fehlende Evidence darstellbar. Explizite Issue-Pfade autorisieren keine gleichnamigen Dateien in anderen Verzeichnissen. GREP/GREP:NOT bleiben repositoryweit; nach einem gequoteten Pattern ist kein scheinbarer Pfadsuffix zulässig. TEST akzeptiert nur die auch in Gate 11 ausführbaren sicheren logischen Namen oder Pytest-Node-IDs mit `::`. Nur ein gültiger Contract kann PlanPosted und danach die workflowabhängige Freigabe erreichen: standard/watch/self/chat warten auf PlanApproved. Eine gültige menschliche Freigabe wird vor dem Dispatch als create-only plan_approval.v1 im bestehenden Authority-State an Repository, Issue, Plan, Contract, Akteur, Methode, Quellen-ID, Zeitpunkt, Transport und vorhandenen Source Snapshot gebunden. Gate-, Review- und Resume-Pfade rekonstruieren diesen Record unabhängig vom aktuellen Statuslabel und revalidieren aktiven Plan, Contract, Subject, Source Revision und ursprüngliche SCM-Evidence. Gatefehler, MANUAL-Wartezustände, status:failed und Restart widerrufen ihn nicht; Statuslabels bleiben Projektion. Signierter Webhook und authentifiziertes Polling verwenden bei derselben Actor-/Zeit-/Plan-/Contractbindung idempotent den zuerst materialisierten Receipt. autonomous/night/patch verwenden für klare Issues die erfolgreiche PlanValidated-Policyfreigabe, warten bei einem Contract mit Klärungsbasis aber ebenfalls auf PlanApproved. Ein gewöhnlicher PlanIssue-Lauf lehnt einen vorhandenen aktiven Plan vor LLM- und Schreibzugriffen ab. Der explizite ReplanIssue-Pfad verlangt eine Begründung, schreibt zuerst einen an Kommentar-ID und Contract-Hash gebundenen Widerruf, entfernt status:approved und status:plan, bestätigt den SCM-Zustand und erzeugt erst dann einen Ersatzplan. R25 verlangt für jeden Ersatzplan ein neues menschliches Freigabeereignis nach seiner Veröffentlichung. Der produktive Replan-/Dashboard-Wiederanlauf nach #920 erzeugt eine neue Versuchskorrelation und bindet den Ersatzplan an einen eigenen Implementation-Branch. Auch in autonomen Profilen erzeugt der Planner human_pending. Vor PlanApproved-/Implement-Dispatch wird eine neue dauerhafte menschliche Approval gegen die ursprüngliche SCM-Quelle revalidiert; eine PlanValidated-Policyfreigabe oder ein erfundener Payload reicht nicht. Der frühere Komponentenbefund einer policyfreigegebenen Ersatzplanung ist für diesen produktiven Weg behoben; kein daraus abgeleiteter Live-/Golden-PASS. Native Gitea-Freigaben behandeln X-Gitea-Event=issues, X-Gitea-Event-Type=issue_label und action=label_updated als authentisierten Trigger. Weil Gitea 1.27.2 kein Label-Delta im Webhook liefert, muss genau ein providerseitiges Label-Timeline-Ereignis mit issue.updated_at korrelieren und status:approved als menschliches ADD nach dem aktiven Plan ausweisen; Actor, Repository, Issue, Plan, Contract und X-Gitea-Delivery werden gebunden. Der Authority-Transport bleibt signed_webhook.

**Bei fehlenden Daten oder Fehlern.** Ein formal ungültiger, fehlender, scopefremder, durch mehrdeutige GREP-Syntax belasteter oder mit einem nicht ausführbaren TEST-Selektor versehener Contract erzeugt genau einen ausdrücklich nicht autoritativen Entwurfs-/Blockierkommentar, kein PlanPosted und über PlanBlocked den fehlgeschlagenen Labelzustand. Ein vorhandener aktiver Plan verlangt explizites Re-Planning. Fehlende Begründung, ein bereits laufender Workflow, nicht bestätigte Labelentfernung, fehlender menschlicher Akteur, Bot-Evidence, ein Freigabeereignis vor dem aktiven Plan oder fehlende/fremde/stale durable Approvalauthority blockieren fail-closed; nach einem Teilfehler wird kein Ersatzplan erzeugt. Ein Statuslabel oder Approvalkommentar allein darf ohne Authority-Store keinen Authority-Record nachträglich erzeugen; widersprüchliche kanalübergreifende Replays blockieren. Bei regulären Erstplänen in autonomen Profilen gilt für klare Issues die Policyfreigabe; eine gebundene Klärungsbasis blockiert bis zur Freigabe des exakten Plans. Dies ist keine normative Ausnahme für Ersatzpläne nach R25; deren oben beschriebene Durchsetzungsgrenze bleibt offen. label_cleared, Removal, fehlende oder mehrdeutige Timeline-Evidence, Actor- oder Zeitabweichungen, historische Approvals, malformed Delivery-IDs, unbekannte Subtypen, fremde Repository- oder Issuebindungen und korrekt signierte Nicht-Approval-Events erzeugen keine Approvalauthority; ein bereits vorhandenes status:approved im Issue-Post-State genügt nie.

**Aussage des Ergebnisses.** Create-only plan_approval.v1 im Authority-State; PlanApproved/PlanValidated mit acceptance_approval; AcceptanceEvidence übernimmt exakt denselben Receipt. AcceptanceApproval trägt Contract-Hash, Plan-Kommentar-ID, Methode, menschlichen Akteur, Quellen-ID und Zeitpunkt. plan_approval.v1 ergänzt Repository, Issue, Transport und vorhandenen Source Snapshot; Gate 11 akzeptiert nur denselben aktiven Contract, dieselbe Planinstanz und denselben Subject.

Codefundstelle `WatchHandler.handle` (`samuel/slices/watch/handler.py:117`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-human-plan-approval--workflowabhängige-menschliche-planfreigabe)

<a id="proc-watch-outcome"></a>

### Fail-closed Watch-Dispatch-Ergebnis (PROC-WATCH-OUTCOME)

**Fail-closed Watch-Dispatch-Ergebnis.** Der synchrone Watch-Slice beobachtet pro Issue und Korrelation die bereits vorhandenen PlanPosted- und terminalen Workflowevents. ErrorMiddleware bildet auch normale Command-Exceptions inhaltlich begrenzt auf ein korreliertes WorkflowAborted ab. Planning zählt nur PlanPosted ohne stärkeren Block-/Abbruchausgang; Approval zählt nur PRCreated oder PRMerged. Das Ergebnis enthält dispatched_failed und eine issuegebundene dispatch_outcomes-Liste. watch --once liefert bei mindestens einem fehlgeschlagenen Dispatch oder fehlendem strukturiertem Scanergebnis Exit 1.

**Bei fehlenden Daten oder Fehlern.** PlanBlocked, WorkflowAborted und andere terminale Fehler sowie ein Dispatch ohne beobachtbaren Erfolgs- oder Fehlerausgang werden fail-closed gezählt. Ein gemischter Batch behält die einzelnen Ausgänge und kann erfolgreiche Nachbarissues nicht in Fehler umdeuten.

**Aussage des Ergebnisses.** Maschinenlesbares Watch-Ergebnis mit dispatched, planned, approved, dispatched_failed und dispatch_outcomes sowie Prozess-Exit von watch --once. Vor Candidate und EvaluationSubject; gebunden an SCM-Issue und Workflow-Korrelation des ScanIssues-Laufs.

Codefundstelle `WatchHandler.handle` (`samuel/slices/watch/handler.py:117`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-watch-outcome--fail-closed-watch-dispatch-ergebnis)

<a id="proc-ac-verifier"></a>

### Tagbasierter ACVerificationHandler (PROC-AC-VERIFIER)

**Tagbasierter ACVerificationHandler.** Planning löst für TEST vor PlanPosted die einzelne effektive Runner-Policy auf, gibt dem Planprompt nur die daraus abgeleitete Selektorgrammar und prüft Installation sowie Selektor ohne Testausführung; der Control-Plane-Befehl gelangt nicht ins LLM. Doctor verwendet denselben Core-Resolver. Der CreatePR-Pfad führt den Handler genau einmal nach bestandenem Required-Preflight und vor Gate 11 in einem detached Worktree des Head-SHA aus; DIFF nutzt die unveränderliche Comparison. GREP/GREP:NOT prüfen ihr vollständiges Pattern repositoryweit über unterstützte Code-/Konfigurationsdateien; Parser und Verifier teilen dieselbe Argumentsemantik und akzeptieren keinen scheinbaren Pfadsuffix nach einem gequoteten Pattern. Bei einem Required-Preflight-Fehler wird der Handler nicht aufgerufen und Gate 11 bleibt skipped_precondition. Gate 11 validiert die erzeugte Evidence ohne zweite Ausführung. MANUAL wird nur mit exaktem menschlichem Receipt passed. Der alte Scoring-Vorlauf ist nicht verdrahtet. Eine optionale operatorgebundene OCI-Python/Pytest-Toolchain wird durch denselben Resolver auf Manifest-/Paket-/Lockbytes und Python-/Plattform-/Releaseidentität geprüft; nur ihre Versionprobe läuft außerhalb des Candidates. Der vorhandene TEST-Prozess verwendet isoliertes Python und read-only Pakete.

**Bei fehlenden Daten oder Fehlern.** Unbekannte Tags, mehrdeutige GREP-Syntax, fehlender TEST-Runner, fehlende Toolchain, runner-inkompatible Selektoren und Verifier-/Worktreefehler ergeben error beziehungsweise blockieren einen neuen Plan nach höchstens einem Retry vor PlanPosted; es gibt kein Umschreiben, keine Installation und keinen Runner-/Full-Suite-Fallback. Test-/Kriteriumsfehler sind failed; fehlende MANUAL-Quittung ist manual_pending. Kein unbekannter Zustand ist erfolgreich.

**Aussage des Ergebnisses.** AcceptanceEvidence mit kriteriumsweisen passed/failed/manual_pending/not_applicable/missing_evidence/error-Statuswerten; IMPORT/TEST weisen das Candidate-Prozessumgebungsprofil aus; historische Scoreevents bleiben nur lesbar. CreatePR-Evidence trägt Repository, Base, Head, Contract-Hash, Policy-Version und -Digest des EvaluationSubject; der Digest umfasst die bootstrapgebundene TEST-Runner-Policy und das Candidate-Prozessumgebungsprofil. Bei aktivierter Toolchain enthält die Runnerpolicy deren Manifestpfad und SHA-256; TEST-Evidence nennt denselben Digest. Ohne Bindung bleibt die bisherige Policy unverändert.

Codefundstelle `ACVerificationHandler.handle` (`samuel/slices/ac_verification/handler.py:842`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-ac-verifier--tagbasierter-acverificationhandler)

<a id="proc-candidate-environment"></a>

### Sterile Candidate-Prozessumgebung (PROC-CANDIDATE-ENVIRONMENT)

**Sterile Candidate-Prozessumgebung.** Eine Core-Funktion erzeugt je IMPORT-/TEST-Prozess ein Environment ausschließlich aus der versionierten Allowlist sowie kurzlebige HOME/TMP/XDG-Verzeichnisse. PATH besteht aus Interpreter-, festen System- und bei absoluter Control-Plane-Konfiguration Runner-Verzeichnissen; der Parent-PATH wird nicht kopiert.

**Bei fehlenden Daten oder Fehlern.** Fehler beim Environment-Aufbau oder Prozessstart ergeben fail-closed error-Evidence. Payloads nennen nur Fehlerklasse und Environment-Profil, nie Environmentwerte.

**Aussage des Ergebnisses.** AcceptanceEvidence und TestRunCompleted nennen process_environment_profile=verifier-sterile.v1; die Runtime-Referenz generiert die exakte Schlüsselallowlist aus dem Core-Modul. Die Profilversion steht in IMPORT-/TEST-Evidence und im EvaluationSubject.policy_digest.

Codefundstelle `verifier_process_environment` (`samuel/core/process_environment.py:72`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-candidate-environment--sterile-candidate-prozessumgebung)

<a id="proc-authority-profile"></a>

### Gebundene Gate-Profilauflösung (PROC-AUTHORITY-PROFILE)

**Gebundene Gate-Profilauflösung.** Standard löst leer/default auf gates.json und audit auf gates.audit.json auf; Self erzwingt gates.self.json unabhängig von SAMUEL_GATES_PROFILE. Legacy-Profil, Legacy-Workflows und der Authority-Schalter sind entfernt.

**Bei fehlenden Daten oder Fehlern.** Veraltete Authority-Settings, Standard mit self/legacy/unbekanntem Profil sowie eine fehlende oder ungültige aktiv ausgewählte Profildatei beenden den Bootstrap vor Bus- und Slice-Wiring mit ValueError.

**Aussage des Ergebnisses.** Aufgelöster gates_profile-Wert und dieselbe vorvalidierte GatesConfigSchema-Instanz werden gemeinsam an PRGatesHandler übergeben; BoundHealingCoordinator ist der einzige verdrahtete Healing-Pfad. Startup-Konfigurationsvertrag vor Candidate und EvaluationSubject; atomare Prozesskonfiguration statt Commit-Evidence.

Codefundstelle `resolve_gate_profile` (`samuel/core/config.py:167`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-authority-profile--gebundene-gate-profilauflösung)

<a id="proc-weighted-scoring"></a>

### Gebundene nicht bindende Qualitätsbeobachtung (PROC-WEIGHTED-SCORING)

**Gebundene nicht bindende Qualitätsbeobachtung.** Evaluation abonniert das vollständige terminale Gate-Event und persistiert über IObservationStore in SQLite. observation_key bindet Subject, Gate-Policy, GateResult-/Observation-Schema und Evidence-Digest; score_key bindet diese Beobachtung an Scoring-Policy und Formel. Jedes automatische AC zählt genau einmal, leere Familien sind n/a, Rohabdeckung bleibt separat. Ein Preflight-Block ohne Gate-11-Evidence ist ausdrücklich not_scoreable. Dashboard und Registry wählen die neueste gültige Herkunfts-/Observation-Schema-/Policy-/Formelserie; nur der attribuierte letzte LLM-Call zählt in deren Denominator, unattribuierte und andere Serien bleiben getrennt.

**Bei fehlenden Daten oder Fehlern.** Fehlende oder ungültige Evidence wird als not_scoreable beziehungsweise GateEvaluationUnavailable gespeichert. ScoreObserved hat keine Workflowkante; Persistenz- oder Berechnungsfehler können den Gateentscheid nicht in einen Erfolg umdeuten.

**Aussage des Ergebnisses.** GateEvaluationCompleted/-Unavailable, immutable SQLite-Observation/Derivation/Terminal und versioniertes ScoreObserved. Vollständig an EvaluationSubject, Gate-Policy, Evidence-Digest sowie je Ableitung an Scoring-Policy und Formelversion gebunden.

Codefundstelle `EvaluationHandler.observe` (`samuel/slices/evaluation/handler.py:59`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-weighted-scoring--gebundene-nicht-bindende-qualitätsbeobachtung)

<a id="proc-bound-healing"></a>

### Einmaliges Healing aus gebundener Acceptance-Evidence (PROC-BOUND-HEALING)

**Einmaliges Healing aus gebundener Acceptance-Evidence.** Der Coordinator klassifiziert nur das aggregierte GateEvaluationCompleted. Genau ein required, real ausgeführter Gate-11-Fehler und genau ein automatisches failed-Kriterium mit Verifier-Evidence Schema 1 dürfen einen LLM-Versuch auslösen; Kind und Pflichtfelder müssen zum AC-Tag passen. skipped_precondition beansprucht keinen Claim und startet kein LLM. Der SQLite-Authority-Port beansprucht observation_key transaktional vor dem LLM-Aufruf und beendet den Claim als attempted mit Outcome; nur das Operator-Kommando kann einen offenen Claim begründet auf abandoned setzen. attempts_used zählt ab HealingAttemptStarted den einen fachlichen Versuch unabhängig von internen Provider-Retries und bleibt davor null; bekannte Antwort-Tokens werden erhalten. Implementierung setzt an evaluation_subject.head_sha an und führt danach alle Gates erneut aus. Vor Claim und LLM-Aufruf muss zusätzlich eine exakte mutation_authority des Referenz-Worker-Laufs Plan-Kommentar, Contract, Approvalquelle, Workspace und Korrelation binden; passive Evaluation ist nie ausreichend. Der produktive Labels-Slice wartet auf den gebundenen Abschluss: ein einzelner Stagefehler ist noch kein terminaler Fehlerstatus. Healing-Erfolg verlangt passende Issue-/Korrelations-/Originbindung sowie aktuellen Contract, Create-PR-Intent und nativen Head.

**Bei fehlenden Daten oder Fehlern.** Mehrere Fehler, MANUAL, missing_evidence, error, not_applicable, Wiederholungsfehler, Authority-/Witness-/Provider-/Budgetfehler, Reconcile, fehlende oder abweichende Mutationsauthority oder ein bereits beanspruchter Versuch führen in WorkflowBlocked; kein zweiter Healing-Versuch.

**Aussage des Ergebnisses.** AcceptanceEvidence mit taggebundenem Evidence-Kern, HealingClassified, HealingAttemptStarted/Completed/Aborted mit Authority-Epoch, fachlicher Attempt- und belegter Tokenzahl, SQLite-Claim claimed|attempted|abandoned und der vollständige Gate-Nachlauf. Ein früheres bound_healing_attempts.json wird checksumgebunden importiert und read-only archiviert. TEST-Auszüge sind auf 500 Zeichen begrenzt und vor der Verschachtelung gegen bekannte Secret-Muster redigiert. Trigger, Kriterium und Branch-Fortsetzung sind an observation_key und den fehlgeschlagenen EvaluationSubject.head_sha gebunden. Die Mutationsauthority bindet zusätzlich Plan-Kommentar, Approvalquelle, Workspace und correlation_id.

Codefundstelle `BoundHealingCoordinator.on_gate_evaluation` (`samuel/slices/healing/bound.py:184`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-bound-healing--einmaliges-healing-aus-gebundener-acceptance-evidence)

<a id="proc-worktree-lifecycle"></a>

### Gemeinsamer Git-Worktree-Lifecycle für Run und Verifikation (PROC-WORKTREE-LIFECYCLE)

**Gemeinsamer Git-Worktree-Lifecycle für Run und Verifikation.** Ein IWorkspaceManager-Port und der GitWorktreeManager-Adapter führen eine transaktionale lokale Registry mit Run- und Verifikationsprofil. Planning verwendet ein kurzlebiges detached Verifikationsprofil für den gegen den Remote-Ref geprüften Base-Commit. Run-Worktrees starten auf genau diesem freigegebenen Commit und bleiben von Implementation über Healing, Commit, Push und synchronen Gate-Nachlauf gebunden; Gate 11 verwendet parallel einen detached Head-SHA-Worktree. Branch-/Workspace-flock, Gits eigene Worktree-Sperre, Kapazitätsbuchung, Quarantäne und kontrolliertes prune schützen den Lifecycle. Quarantänen tragen eine 168-Stunden-Operatorfrist ohne automatische Löschung; nur ein begründetes Discard terminalisiert geprüfte Evidence. Die Commit-Finalisierung bindet Parent und write-tree, umgeht geerbte Hooks per commit-tree und bewegt die Ref per update-ref-CAS. Author und Committer verwenden ein vollständiges Operatorpaar oder die stabile nicht-menschliche Referenzidentität; Attribution erteilt keine Authority und schreibt keine Git-Konfiguration. Ein gemeinsamer IGitTransportAuth-Port bindet alle Netzwerk-Fetches/-Pushes an das konfigurierte HTTP-Repository und delegiert das Credential ausschließlich über den installierten absoluten Askpass-Helper in das jeweilige Kindprozess-Environment; lokale Git- und Candidateprozesse bleiben credentialfrei. Das Referenz-Image installiert die dafür erforderliche Git-Runtime aus einer unveränderlichen, vertraglich gebundenen Debian-Snapshot- und Paketversion; Health und Publish-Probe prüfen ihre Ausführbarkeit.

**Bei fehlenden Daten oder Fehlern.** Eine fehlende oder nicht ausführbare Git-Runtime sowie ein partielles Author-Override blockieren vor einem Commit; Werte aus unterschiedlichen Identitätsquellen werden nicht gemischt. Gefährliche GIT-Pfadoverrides, Netzwerkdateisystem, Verzeichnisüberlappung, fehlender Platz, volle Quarantäne, konkurrierende Eigentümer sowie Git-/CAS-/Signing-Fehler blockieren fail-closed. Fehlendes Credential oder Gitea-Benutzername, fremde/credentialtragende Remote-URL, SSH-Schema, nicht vertrauenswürdiger Askpass-Helper und nicht autorisierte Netzwerkoperation blockieren mit begrenztem Code; es gibt keinen interaktiven, globalen oder persistenten Credential-Fallback. Unerwartet abgebrochene Run-Worktrees bleiben bis zur Resume-Klassifikation erhalten; nur verwaiste oder abweichende Zustände werden quarantänisiert. Aktive und quarantänisierte Evidence wird weder automatisch entfernt noch von git worktree prune verworfen.

**Aussage des Ergebnisses.** Workspace-Registry, CLI list/inspect/prune/quarantine, CodeGenerated.workspace_id, Content-Intent/Postcondition, system_packages-Policy samt Manifestbindung und Runtime-Probe sowie reale Linked-Worktree-, Mehrprozess-, Hook-, CAS-, Kapazitäts-, Git-Health-, frische Identitäts- und #603-Tests. Transporttests prüfen Remote-/Operationsbindung, Argv-/Config-Freiheit, fehlende Credentials, Helper-Vertrauen und die sterile Candidate-Umgebung. workspace_id bindet Repository, Correlation/Run und Branch beziehungsweise Base-/Head-SHA; Planning- und Gate-Verifikationsworktrees prüfen den exakten PlanningSourceSnapshot beziehungsweise EvaluationSubject-Head. Commit-Intents binden workspace_id, Parent und Tree.

Codefundstelle `GitWorktreeManager` (`samuel/adapters/workspace/git.py:174`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-worktree-lifecycle--gemeinsamer-git-worktree-lifecycle-für-run-und-verifikation)

<a id="proc-bound-finalization-resume"></a>

### Gebundene Finalisierung nach Prozessneustart (PROC-BOUND-FINALIZATION-RESUME)

**Gebundene Finalisierung nach Prozessneustart.** ResumePending wird beim vollständig verdrahteten Bootstrap, vor jedem Watch-Zyklus oder operatorgeführt dispatcht. ResumeCoordinator klassifiziert persistierte Checkpoints und verwendet für die Wirkung den bestehenden Implement- und Gate-/PR-Commandpfad. Resumefähig sind ausschließlich commit_pending, push_pending, gates_pending und pr_pending. Die Übernahme erfolgt OS-Lock zuerst, danach abgelaufenes Lease per CAS, vollständiges Binding-/Git-Prädikat und SCM-Abgleich. Commit wird über Parent/Tree, Push über Remote-Revision und PR primär über notierte Nummer beziehungsweise im API-/Notierungsfenster über einen backendneutralen Marker identifiziert. Terminale Ereignisse schreiben vor Cleanup einen restartfesten Tombstone. CLI list/inspect teilen dieselbe passive Diagnoseansicht mit dem Koordinator und öffnen vorhandenen State lesend ohne Bootstrap, Projektcheckout oder SCM-/LLM-Credentials; schreibende Operatoraktionen behalten ihre Guards. #920 ergänzt einen ausdrücklich begründeten Neustart ab Planung über Dashboard/CLI. Create-only Ausführungs-/Abschluss-/Beendigungs-/Neustartbelege im vorhandenen Authority-State sperren terminale und ungeklärte Versuche unabhängig von Startlabels. Die gescheiterte Historie bleibt unverändert; neuer Versuch, neuer Branch und neue menschliche Freigabe. Resume bleibt bei bestehenden technischen Grenzen; MANUAL ist reguläres Warten. #956 projiziert die abschließenden Labels aus demselben gebundenen Ausführungsjournal. Watch und wiederholte native Planfreigaben prüfen vor automatischem Dispatch den aktuellen Versuch; Labelwrite-Ausfälle und Statuswidersprüche erteilen keine neue Aufnahme. Terminale Kommentare und Labelwrites erhalten dauerhafte Deduplizierungs-/Readbackbelege, ohne neue Retryauthority.

**Bei fehlenden Daten oder Fehlern.** Reconcile, lebender OS-Lock oder Lease, fehlender Contract, Base-/Policy-/Schema-/Signing-Drift, Dirty-/Index-/HEAD-/Remote-Drift, mehrdeutiger oder abweichender PR sowie Store-/SCM-Unverfügbarkeit blockieren oder quarantänisieren mit begrenztem Reason-Code. Es gibt keinen Hard-Reset, Force-Push, zweiten PR und keine Rekonstruktion eines LLM-Rounds. Abandon und Cleanup verlangen getrennte begründete Operatoraktionen. Ungeklärte externe Wirkungen, offene PRs und unbestätigte Labelbereinigung verhindern Beendigung/Neuplanung. Alte Zustellungen und veraltete Bedienversionen erzeugen keine neue Arbeit. Label- und Kommentarantworten bleiben bei Teilausfällen unconfirmed; keine automatische Schreibwiederholung. Fremde oder veraltete Bindungen verändern keine Labels. Vorhandenes help wanted bleibt ohne Erledigungsnachweis erhalten.

**Aussage des Ergebnisses.** SQLite-Checkpoints, Leases, Intents und Terminal-Tombstones; Worktree-Registry/OS-Lock; ResumeAttempted, ResumeCompleted und ResumeBlocked; Health/State/Dashboard-Status enabled, pending, blocked und last outcome; Operator-CLI list, inspect, attempt/resume, abandon und cleanup. Checkpoint und Intents binden Repository, Issue, correlation_id, Workflow, Boundary, Branch/Base, workspace_id, Contract-Hash, Gate-Policy-Version/-Digest, Gate-/Observation-Schema, Signing-Policy sowie erwarteten Parent/Tree beziehungsweise Candidate-Head.

Codefundstelle `ResumeCoordinator` (`samuel/slices/resume/handler.py:135`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#proc-bound-finalization-resume--gebundene-finalisierung-nach-prozessneustart)

<a id="state-authority-persistence"></a>

### Transaktionaler lokaler Autoritätszustand mit Restore-Witness (STATE-AUTHORITY-PERSISTENCE)

**Transaktionaler lokaler Autoritätszustand mit Restore-Witness.** SQLite-Schema v10 trennt Healing-Claims, diagnostische Round- und resumefähige Finalisierungs-Checkpoints, Operations-Intents, Leases, Restore-Operationen, Reconcile-Inventar, Authority-Metadaten, Managed-Backup-Registry, Retention-Kategorie-Autorität, Ausführungsbelege sowie Workflow-Budgetzulassungen und physische Attempt-Reservationen. Jeder autoritative Übergang erhöht die DB-Epoch und aktualisiert synchron einen separaten Witness, bevor eine abhängige externe Wirkung beginnen darf. Ein eigener Lifecycle-flock hält Leser und Schreiber während eines unterstützten Restore-Austauschs außerhalb; Staging-Prüfung, persistierter Sentinel, atomarer DB-Wechsel, neue instance_uuid und global monotone Epoch führen danach zwingend in einen vollständigen Operator-Reconcile. Commit, Push und PR-Erstellung schreiben den Intent vor der Wirkung und die unmittelbar beobachtete Postcondition danach. Startup, Watch und Operator dispatchen ausschließlich resume_eligible Finalisierungszustände über PROC-BOUND-FINALIZATION-RESUME.

**Bei fehlenden Daten oder Fehlern.** DB-/Witness-Writefehler blockieren vor der nächsten abhängigen Wirkung. Fehlender oder fremder Witness, Epoch-Rückstand, Restore-Sentinel oder eine höhere optionale Audit-Epoch führt sichtbar in Reconcile; Reconcile blockiert Healing und Resume. Ein Restore mit offener Operation verlangt explizite Supersession. scan_failed wird nur durch einen erfolgreichen vollständigen Rescan verlassen; Abschluss verlangt null unresolved Einträge. Postcondition unbekannt oder abweichend bleibt unresolved beziehungsweise mismatch und wird nicht blind wiederholt.

**Aussage des Ergebnisses.** SQLite-Tabellen einschließlich workflow_budget_admissions und llm_budget_attempts, Restore-Operation/Reconcile-Inventar, Authority-Epoch, samuel-state-authority.json, Restore-Sentinel, payloadfreie state status/dump-Zähler, AuthorityReconcileRequired sowie der Audit-Serienschnitt authority.v2 mit instance_uuid und Authority-Epoch in Healing-/CodeGenerated-/PRCreated-/Workflow-Budget-Ereignissen. Claims binden observation_key; Checkpoints binden Repository-/Issue-/Korrelation-/Workflow-/Boundary-/Branch-/Base-/Head-/Workspace- und Policy-/Schemafelder; Intents binden Operation und erwarteten Candidatezustand. Die Wirkungsvoraussetzungen stehen getrennt in PROC-BOUND-FINALIZATION-RESUME.

Codefundstelle `SQLiteAuthorityStateStore` (`samuel/adapters/state/sqlite.py:3557`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#state-authority-persistence--transaktionaler-lokaler-autoritätszustand-mit-restore-witness)

<a id="evid-dashboard-workflow-outcome"></a>

### Outcome-gebundene Workflow-Stage-Darstellung (EVID-DASHBOARD-WORKFLOW-OUTCOME)

**Outcome-gebundene Workflow-Stage-Darstellung.** CreatePR bleibt ohne PRCreated pending; ein terminal blockiertes Gate-Outcome markiert Gates failed und den nicht erreichten PR-Pfad blocked. HealingClassified ohne HealingAttemptStarted oder korrespondierende Attempt-Evidence bleibt not_attempted mit Attempt-Zähler 0. Planning, Implementation, gebundenes Healing und Review legen Issue und Workflow-Korrelation in einen gemeinsamen Core-Kontext; MeteringLLMAdapter übernimmt sie auf LLMCallCompleted und kennzeichnet die Bindung. Der Runtime-Logging-Bridge übernimmt dieselbe Korrelation auf DiagnosticRaised, sodass Retry-/Warn-Diagnosen innerhalb des vorhandenen Laufs bleiben. Planning publiziert einen ausgeschöpften typisierten Providerfehler als korreliertes LLMUnavailable und PlanBlocked. Eine gemeinsame Core-Reduktion klassifiziert die vollständig sortierte Ereignisfolge für Run-Projektion, Dashboard und Replay: PlanBlocked, LLMUnavailable, WorkflowBlocked, WorkflowAborted, PRCreationFailed und EvaluationSubjectInvalidated sind terminale Fehlerausgänge; PRCreated ist nur ohne nachgelagerten Reviewauftrag ein Erfolgsausgang; ReviewCompleted beendet den Reviewauftrag als reviewed, PRMerged als merged. ReviewBlocked und MergeOutcomeUnknown sind terminale Blockaden. GateFailed, EvalFailed, TokenLimitHit und HealingAborted bleiben Stage-Evidence. Die Problemprojektion bewahrt die Issue-Zuordnung jeder gruppierten Instanz und behauptet bei mehreren Issues keine einzelne Gruppen-Issue. Sicherheits-, Log-, Problem- und Statusansicht verwenden dieselbe Event-Baseline-Severity; Security-Details trennen externe Signaturfehler, interne Integritätsverletzungen und sonstige Supply-Chain-Ereignisse. Die redigierte SQLite-Projektion bleibt unabhängig von Auditrotation. Passive Candidate-Läufe werden als nichtterminal pending, terminal evaluated oder terminal blocked reduziert; die Gates-Stufe zeigt denselben Zustand ohne PR- oder Labelclaim. #890 hält unterschiedliche Ereignis-/Gatearten auch bei gemeinsamem Fingerprint getrennt. Pro Vorkommnis zeigt die Problemtabelle höchstens zehn weitere Warn-/Fehlermeldungen derselben Issue/Korrelation aus dem Auditfenster; explizite Subject-/Repositorywidersprüche werden ausgeschlossen. Der bestehende Core-Formatter liefert konkrete Prüf-/Behebungsschritte auch für den terminalen SCM-Kommentar. Secret-Gate und nicht zulässiges Healing bleiben verschiedene Befunde; gemeinsame Korrelation beweist keine Kausalität. Keine neuen Aktionen, Retryrechte oder historischen Evidenceänderungen.

**Bei fehlenden Daten oder Fehlern.** Fehlende Outcome-Evidence wird nicht als Erfolg oder ausgeführter Fehlversuch hochgestuft. LLM-Aufrufe ohne gebundenen Workflow-Kontext erhalten eine unabhängige Event-ID und workflow_correlation_bound=false; Issue oder Zeitnähe werden nicht als Ersatzbindung verwendet. Ausschließlich historische beziehungsweise ausdrücklich ungebundene LLM-Telemetrie wird status=unbound und aus Runzahl/Trend ausgeschlossen. Bootstrap und Operator-CLI reklassifizieren vorhandene Projektionen idempotent; Projection-Write-Fehler blockieren den Workflow nicht und werden über DLQ/Auditdiagnose/State-Health sichtbar.

**Aussage des Ergebnisses.** Workflow-Liste und -Detail mit gemeinsam reduziertem Status, kausalem last_event samt Eventzeit sowie done/failed/pending/blocked/not_attempted, outcomegebundenen Zählern und zugehörigem Auditgrund. Gate- und PR-Aussagen stammen aus GateEvaluationCompleted beziehungsweise PRCreated/PRCreationFailed/EvaluationSubjectInvalidated. Worker-LLM-Telemetrie übernimmt Issue und correlation_id aus dem synchronen Core-Workflow-Kontext; die Stage- und Call-Zuordnung ist damit an denselben Workflow-Lauf gebunden, nicht an einen Providerparameter oder eine Heuristik.

Codefundstelle `get_workflow_issue_detail` (`samuel/slices/dashboard/data.py:1554`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-dashboard-workflow-outcome--outcome-gebundene-workflow-stage-darstellung)

<a id="evid-audit-redaction"></a>

### Flache Audit-Payload-Secret-Redaktion (EVID-AUDIT-REDACTION)

**Flache Audit-Payload-Secret-Redaktion.** Verwendet dieselbe zentrale Regelquelle wie der Diff-Scanner und ersetzt deren Signaturen nur in top-level Stringwerten; verschachtelte Objekte und unbekannte Secretformate bleiben unberührt.

**Bei fehlenden Daten oder Fehlern.** Unbekannte oder verschachtelte Secrets können in Evidence gelangen.

**Aussage des Ergebnisses.** Redigierte JSONL/SARIF-Payload. Unabhängig vom Subject.

Codefundstelle `_scrub_payload` (`samuel/core/bus.py:405`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-audit-redaction--flache-audit-payload-secret-redaktion)

<a id="evid-audit-hmac"></a>

### Optionale JSONL-HMAC-Kette (EVID-AUDIT-HMAC)

**Optionale JSONL-HMAC-Kette.** Nur bei gesetztem SAMUEL_AUDIT_HMAC_KEY; lokale POSIX-Prozesse sperren die aktuelle Rotationsdatei exklusiv, verifizieren ihren letzten Record und berechnen den nächsten HMAC gegen diesen einen Dateikopf. Das schützt lokale Records, nicht die Vollständigkeit oder den Host gegen Schlüsselkompromittierung.

**Bei fehlenden Daten oder Fehlern.** Ohne Key normales unverkettetes JSONL. Bei fehlender POSIX-flock-Unterstützung, ungültigem, unsigniertem oder manipuliertem Tail sowie Schreibfehlern wird der signierte Append verweigert. Die Fallback-Datei ist eine separate Kette; Verifikation bleibt ein separater Aufruf.

**Aussage des Ergebnisses.** prev_hash/hmac-Felder und verify_chain. Records können Subject tragen, Kette selbst ist logbezogen.

Codefundstelle `JSONLAuditSink` (`samuel/adapters/audit/jsonl.py:97`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-audit-hmac--optionale-jsonl-hmac-kette)

<a id="evid-sarif-export"></a>

### Write-only SARIF-Findings-Export (EVID-SARIF-EXPORT)

**Write-only SARIF-Findings-Export.** Exportiert Findings; kein Ingest, keine Tool-Attestation und keine allgemeine Subject-Bindung.

**Bei fehlenden Daten oder Fehlern.** Nicht als Finding klassifizierte Events erscheinen nicht in SARIF; JSONL bleibt separater Sink.

**Aussage des Ergebnisses.** SARIF-Datei. Nur wenn das Quellereignis Subjectdaten enthält.

Codefundstelle `SARIFAuditSink` (`samuel/adapters/audit/sarif.py:60`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-sarif-export--write-only-sarif-findings-export)

<a id="evid-scm-check-advisory"></a>

### Externe SCM-Check-Advisory-Bewertung (EVID-SCM-CHECK-ADVISORY)

**Externe SCM-Check-Advisory-Bewertung.** samuel evidence assess liest einen expliziten Gitea-Actions-Run, projiziert nur benötigte Run-, PR-, Workflow-, Job- und Commit-Status-Facts und trennt diese vom versionierten Assessment. Ergebnis, in-toto-Statement-v1-Rahmen und immutable Observation tragen dauerhaft role=advisory und authority=none.

**Bei fehlenden Daten oder Fehlern.** Ungültige Identität, falsche Base-/Head-SHA, Attempt-, Workflow- oder Statusabweichung, Widerspruch, Stale Evidence, Parserfehler und Größenüberschreitung führen zu Exit 1. Fehlende nicht autorisierende Facts bleiben als Findings sichtbar; kein Fehlerpfad dispatcht oder mutiert.

**Aussage des Ergebnisses.** Versioniertes SCMCheckAssessment mit Provider-Evidence-Digest, Findings, Original-Run-Referenz und in-toto-Statement-v1-Rahmen im vorhandenen SQLite-Observation-Store. Vollständiger EvaluationSubject wird gegen Providerinstanz/Repository, PR-Base/-Head, Run/Attempt, Workflow und operatorseitigen Statuskontext geprüft; Verification-Request-Bindung bleibt explizit unbelegt.

Codefundstelle `assess_scm_check_evidence` (`samuel/core/external_evidence.py:389`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-scm-check-advisory--externe-scm-check-advisory-bewertung)

<a id="scm-webhook-hmac"></a>

### Optionale Webhook-HMAC-Verifikation (SCM-WEBHOOK-HMAC)

**Optionale Webhook-HMAC-Verifikation.** Bei gesetztem SLICE_HMAC_KEY wird sha256-HMAC vor dem Event-Mapping gegen die unveränderten HTTP-Request-Bytes geprüft. Native Gitea-Requests akzeptieren in X-Gitea-Signature ausschließlich einen unpräfixierten kleingeschriebenen 64-stelligen Hexdigest; GitHub-Requests akzeptieren in X-Hub-Signature-256 ausschließlich sha256=<digest>. Der Provider wird aus den konkreten Headern gebunden, Formate werden nicht permissiv vermischt und der Digestvergleich ist constant-time. Ohne Secret werden nicht autorisierende Webhooks akzeptiert; menschliche Planfreigaben über Webhook verlangen zusätzlich einen verifizierten HMAC-Transport und den durable Authority-State.

**Bei fehlenden Daten oder Fehlern.** Fehlende Raw-Body-Evidence, fehlende oder malformed Signatur, unbekanntes Providerformat und falscher Digest ergeben 401 und TamperDetected; ein fehlender Schlüssel deaktiviert die allgemeine Webhookprüfung, blockiert aber jeden Webhook-Planapproval vor PlanApproved.

**Aussage des Ergebnisses.** Begrenzte Logs für Request-Eingang, Provider/Eventtyp, Signaturergebnis und Mappingausgang sowie TamperDetected und HTTP-Status; keine Signatur, kein Secret und keine vollständige Payload werden persistiert. Webhookereignis vor Candidate, nicht EvaluationSubject.

Codefundstelle `_verify_signature` (`samuel/adapters/api/webhooks.py:997`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#scm-webhook-hmac--optionale-webhook-hmac-verifikation)

<a id="evid-context-hmac"></a>

### Optionale Context-Ausgabe-HMAC ohne Konsumentenprüfung (EVID-CONTEXT-HMAC)

**Optionale Context-Ausgabe-HMAC ohne Konsumentenprüfung.** ContextHandler erzeugt bei vorhandenem Key ein signature-Feld; kein produktiver Folgeschritt verifiziert es als Schranke.

**Bei fehlenden Daten oder Fehlern.** Ohne Key keine Signatur; manipulierte Signatur wird im aktiven Workflow nicht geprüft.

**Aussage des Ergebnisses.** signature-Feld im Handlerresultat. Pre-Candidate-Context, nicht EvaluationSubject.

Codefundstelle `ContextHandler.handle` (`samuel/slices/context/handler.py:64`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#evid-context-hmac--optionale-context-ausgabe-hmac-ohne-konsumentenprüfung)

<a id="sec-installed-cli-entrypoint"></a>

### Installierter Console-Entry-Point als Prozessherkunft (SEC-INSTALLED-CLI-ENTRYPOINT)

**Installierter Console-Entry-Point als Prozessherkunft.** Unterstützte Operator-, systemd- und Containerpfade starten das installierte Console-Script `samuel`; systemd löst seinen absoluten Pfad auf und blockiert ohne Script, der Containervertrag weist Modul-Entrypoints zurück.

**Bei fehlenden Daten oder Fehlern.** Ein fehlender Console-Entry-Point blockiert die Service-Generierung. `python -m samuel` aus einem fremden Repository ist ausdrücklich kein unterstützter Betriebsweg, weil fremder Code vor einer eigenen Prüfung importiert werden kann.

**Aussage des Ergebnisses.** Fremd-Working-Directory-Regressionstest, systemd-Unit-Vertrag und offline geprüfter Container-Entrypoint. Bindet die Prozessherkunft an die installierte Distribution vor CLI/Bootstrap; Working Directory und PROJECT_ROOT bleiben Arbeitskontext ohne Importauthority.

Codefundstelle `samuel = "samuel.cli:main"` (`pyproject.toml:54`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-installed-cli-entrypoint--installierter-console-entry-point-als-prozessherkunft)

<a id="ops-atomic-local-release"></a>

### Manifestgebundene lokale Release-Aktivierung (OPS-ATOMIC-LOCAL-RELEASE)

**Manifestgebundene lokale Release-Aktivierung.** Der Installer legt aus manifestgebundenem Wheel und hashgebundenem Runtime-Lock eine neue versionierte Geschwister-venv an, prüft Console-Script, Paketmetadaten, Importpfad, Version und vollständige Revision isoliert und schaltet erst danach einen stabilen current-Symlink per Compare-and-swap atomar um. Konfiguration, State, Logs und Service-Daten liegen außerhalb des Core.

**Bei fehlenden Daten oder Fehlern.** Digest-, Versions-, Revisions- oder Importwiderspruch, ein bestehendes Versionsverzeichnis, ein unerwarteter current-Stand sowie unklassifizierte Produkt-Overlays blockieren. Der bisher aktive Release bleibt unverändert; es gibt keinen stillen Fallback und keinen automatischen State-Rollback.

**Aussage des Ergebnisses.** Release-Receipt, isolierter Runtime-Probe-Lauf, atomarer current-Symlink und reale D0-Upgrade-Evidence nach Veröffentlichung. Bindet den aktivierbaren lokalen Core an genau ein Release-Manifest, eine Produktversion, eine vollständige Quellrevision, ein Wheel und einen Runtime-Lock; Persistenzpfade sind keine Produktidentitätsquelle.

Codefundstelle `main` (`samuel/local_release.py:916`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-atomic-local-release--manifestgebundene-lokale-release-aktivierung)

<a id="scm-required-head-check"></a>

### Nativer Required CI Check am PR-Mergepunkt (SCM-REQUIRED-HEAD-CHECK)

**Nativer Required CI Check am PR-Mergepunkt.** SCM_REQUIRED_STATUS_CONTEXT definiert genau einen Soll-Kontext; bei fehlender Variable gilt der sichtbar gemeldete ausgelieferte Default. Setup und Dashboard persistieren den Wert, Doctor vergleicht ihn exakt mit der nativen Gitea-Regel. Die reale positive und negative Qualification aus #694 steht noch aus. Doctor prüft außerdem den nativen GitHub-Branchschutz einschließlich Enterprise fail-closed. Ein separater geschützter temporärer Token-Dateipfad wird ausschließlich für den gezielten Branchschutz-GET verwendet; normales Repo-GET behält den Runtimebot.

**Bei fehlenden Daten oder Fehlern.** Leere oder mehrzeilige Sollwerte, fehlender Lesezugriff, fehlende Regeln und jede Kontextabweichung blockieren fail-closed. Fehlende, wartende, fehlgeschlagene oder nur für einen anderen Head vorhandene Statuswerte blockieren den PR-Merge.

**Aussage des Ergebnisses.** Deterministische Config-, Setup-, Doctor-, Policy-Digest- und Resume-Drifttests; bestehender Live-Regel- und Statusnachweis aus #441. Der neue Live-Nachweis für #694 bleibt Abschlussbedingung. Provider und effektiver Soll-Kontext sind Bestandteil des Gate-Policy-Digests und damit der Evidence- und Resume-Bindung; der externe SCM-Status bleibt an den aktuellen PR-Head gebunden.

Codefundstelle `resolve_scm_required_status_context` (`samuel/core/config.py:365`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#scm-required-head-check--nativer-required-ci-check-am-pr-mergepunkt)

<a id="scm-direct-push-protection"></a>

### Schutz vor normalen direkten Pushes auf main (SCM-DIRECT-PUSH-PROTECTION)

**Schutz vor normalen direkten Pushes auf main.** Auf der auditierten Gitea-Instanz ist die native main-Regel mit enable_push=false, leeren Push-/Force-Allowlists, deaktiviertem Force-Push, exaktem konfiguriertem Required Check und gesperrtem Admin-Merge-Override aktiv. Normale Fast-Forward-/Force-Pushes und Branch-Löschung wurden live abgelehnt.

**Bei fehlenden Daten oder Fehlern.** Doctor meldet einen ungültigen Soll-Kontext, fehlenden Lesezugriff, eine fehlende Regel und jede Abweichung vom effektiven SCM_REQUIRED_STATUS_CONTEXT eindeutig als Release-Blocker; andere Installationen sind bis zu diesem Betriebsnachweis nicht freigegeben.

**Aussage des Ergebnisses.** Deterministische Policy-, Sollwert- und Doctor-Tests sowie positive/negative Live-Nachweise in #528; die installationsspezifische Live-Qualification des neuen Sollwertpfads bleibt in #694 offen. Direkte Ref-Updates auf main sind unabhängig vom Absender gesperrt; PR-Merges verwenden den Gitea-Status des aktuellen Head-SHA. Provider und erwarteter Kontext sind in den Gate-Policy-Digest gebunden.

Codefundstelle `gitea_release_policy_deviations` (`samuel/slices/setup/env_io.py:53`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#scm-direct-push-protection--schutz-vor-normalen-direkten-pushes-auf-main)

<a id="priv-retention-report"></a>

### Digestgebundener Retention-Vertrag mit deaktiviertem Vollzugsfundament (PRIV-RETENTION-REPORT)

**Digestgebundener Retention-Vertrag mit deaktiviertem Vollzugsfundament.** Schema v10 stellt über IRetentionStateStore 26 State-Tabellen einschließlich der konservativ klassifizierten Identity- und Workflow-Budgettabellen bereit; der Privacy-Slice ergänzt Workspace-Registry, Audit-JSONL und Quarantäne zu 29 Kategorien. IRetentionExecutionStore besitzt keinen generischen Tabellen-/SQL-Zugriff und registriert ausschließlich score_derivations als Löschstrategie. Kategorie-Zustände, gebundene Cutoff-/Aktivierungszeiten und append-only Ausführungsbelege sind persistent. Dry-Run erzeugt einen Digest über Kategorie-/Profilpolicy einschließlich Klassifikations-/Schutzvertrag, Plan-Schemaserie, absoluten UTC-Cutoff, Anker und sortierte SHA-256-Objektidentitäten des ausgewerteten Kandidatenstatus. Aktivierung prüft die effektive Kalenderfrist an der serverseitigen Grantzeit; Ausführung revalidiert Katalog, Klassifikation und Kandidaten transaktional. Historische Receipts werden identitätsgeprüft ohne neue Wirkung gelesen. Dashboard-Health projiziert Not-Aus, Pending-Review, Digests, Grantzeit und letzte Wirkung passiv und payloadfrei. Aktivierung und Ausführung sind ausschließlich operatorgeführt; es gibt keinen Scheduler. Alle ausgelieferten Kategorien bleiben report_only und die globale Notabschaltung bleibt aktiv.

**Bei fehlenden Daten oder Fehlern.** Unbekannte Config-/Schemaobjekte, unvollständige Klassifikation, nicht allowlist-fähiges enforce, zu junge Cutoffs, fehlende oder alte ungebundene Grantdaten, veraltete Review-/Planbindung, Kandidatendrift, Reconcile, Notabschaltung und suspendierte Kategorien blockieren fail-closed. Ein Löschfehler rollt Kandidaten und Receipt gemeinsam zurück und suspendiert die Kategorie; Restore setzt den Stop und suspendiert bestehende Vollzugsautorität. Ein identischer abgeschlossener Plan liefert auch nach Stop oder Policywechsel idempotent denselben integritätsgeprüften Receipt.

**Aussage des Ergebnisses.** samuel retention dry-run|approve|activate|suspend|pause|unpause|execute --json, Schema-/Restore-Migrationstests, Canary-, Restart-, Repeat-, Plan-Drift- und Transaktionsabbruchtests, append-only Authority-/Execution-Records sowie State-/Health-/Dashboard-Sicht auf Stop, Pending-Review, Digests, Grantzeit und letzte Ausführung. Kategorie-Autorität bindet Kategorie-ID, Kategorie-Digest, Profil-/Rollendigest und bei enforce Plan-Digest, absoluten Grant-Cutoff und serverseitige Aktivierungszeit. Der Plan bindet die Schemaserie retention-execution-plan.v1, absoluten UTC-Cutoff, Anker, den klassifizierten Schutzvertrag und privacy-sichere score_key-Identitäten des aktuell ungeschützten Kandidatensatzes. Der Ausführungsbeleg bindet diese Werte zusätzlich an Authority-Epoch und Ausführungszeit; Restore entzieht der gebackupten Autorität die Wirksamkeit.

Codefundstelle `RetentionCoordinator` (`samuel/slices/privacy/retention.py:40`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#priv-retention-report--digestgebundener-retention-vertrag-mit-deaktiviertem-vollzugsfundament)

<a id="ops-configuration-freeze"></a>

### Expliziter Operator-Konfigurationsmodus und Produktions-Freeze (OPS-CONFIGURATION-FREEZE)

**Expliziter Operator-Konfigurationsmodus und Produktions-Freeze.** ConfigurationAuthority erhält den allgemeinen Production-Freeze. Der ausdrücklich registrierte LLM-Bereich nutzt ConfigurationSession im vorhandenen Authority-State: CAS serialisiert Moduseintritt, Arbeitszulassung und Browserversionen. Planfreigabe, MANUAL, erforderliches Review und ungeklärte fortsetzbare Vorgänge blockieren; fertig reviewte PRs benötigen keinen Human Merge für den Wechsel. Der gemeinsame Entwurf umfasst Aufgaben, Default/Fallbacks, Promptauswahl und Operator-Promptdateien. Nach Validierung, durablem Wiederherstellungsstand und Dateireadback aktiviert ein stabiler LLMRuntime-Verweis den gesamten Adaptergraphen. Andere Prozesse laden die Revision vor neuer Arbeit. Schedules bleiben pro Aufruf dynamisch; Budgets/Verbrauch bleiben erhalten. Production erhält nur für llm.json, llm/defaults.json und den privaten Ordner llm/prompts schreibbare Bind-Mounts. Setup ersetzt diese Mountliste, damit atomare JSON-Writes möglich bleiben; registrierte Projekt-/Toolchain-Mounts werden danach ergänzt. Erstinstallation und andere Setupfunktionen behalten ihre bisherigen Pfade. Ein über den #920-Operatorweg sicher beendeter Versuch gibt nach Widerruf/Checkpointaufgabe/Labelreadback seinen Issueblocker frei; andere offene Arbeit bleibt sperrend.

**Bei fehlenden Daten oder Fehlern.** Keine automatische Freigabe nach Browserverlust, Timeout oder Prozessabbruch. Apply-/Restorefehler halten den Modus gesperrt. Explizite Wiederherstellung ist versioniert und gegen gleichzeitige Aktionen prozessübergreifend gesperrt. Watch verschiebt den Scan; Webhooks liefern wiederholbares HTTP503 vor Deduplication. Lokale ungültige Werte blockieren, Benchmarks sind advisory und optionale fehlgeschlagene Probes erfordern bewusste Bestätigung. Allgemeine Setupwrites bleiben HTTP409 configuration_frozen.

**Aussage des Ergebnisses.** Handler-, reale lokale HTTP-/Identity-/CSRF-, Mehrprozess-/Crash-, Race-, Stale-Tab-, Probe-/Override- und Restoretests. Bestehende Setupregressionen bleiben erhalten. Reale Deploymentqualification auf einer separat installierten Releaseversion bleibt offen; kein Golden-/D0-PASS. Beim ersten Rollout müssen alle Prozesse auf denselben neuen Binärstand wechseln. Installation mit gemeinsamem Config-/Authority-State, Modus-Owner, CAS-Version, Change-ID, Runtime-Revision, vorherige und geplante LLM-Dokumente sowie aufgelöste Routen und Promptdigest. configuration:write, bestehendes CSRF und frische lokale Reauth bleiben erforderlich; provider:probe ist getrennt.

Codefundstelle `ConfigurationAuthority` (`samuel/core/configuration_mode.py:115`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-configuration-freeze--expliziter-operator-konfigurationsmodus-und-produktions-freeze)

<a id="sec-local-dashboard-identity"></a>

### Lokaler Dashboard-Identity-Provider mit explizitem Cutover (SEC-LOCAL-DASHBOARD-IDENTITY)

**Lokaler Dashboard-Identity-Provider mit explizitem Cutover.** config/auth.json wählt genau legacy_api_key oder local_identity. Legacy startet ohne SAMUEL_API_KEY nicht. Local Identity verwendet Argon2, unabhängige kombinierbare Rollen, routegebundene Permissions, opaque instanzgebundene Sessions, absolute/Idle-Limits, CSRF, frische Reauthentisierung, selektiven/global bestätigten Widerruf und explizit berechtigte Automation-Token. Bootstrap, Cutover und Recovery sind schmale lokale CLI-Pfade.

**Bei fehlenden Daten oder Fehlern.** Unbekannte oder unvollständige Auth-Konfiguration blockiert den Start. Local Identity fällt nie auf den Legacy-Key zurück. Falsche/zu häufige Logins, fehlende Permission, CSRF-Fehler, stale Reauthentisierung, letzter-Administrator-Verlust und unbestätigter Cutover blockieren. Restore widerruft Sessions/Token und setzt recovery_pending bis zum lokalen Recovery.

**Aussage des Ergebnisses.** Argon2-, Rollen-, Session-Neustart/Idle-, CSRF-, Rate-Limit-, Restore-/Recovery-, Legacy-No-Fallback-, HTTP-Permission-, Automation-Token- und CLI-Cutovertests. Browserregressionen prüfen verspätete 401 nach Sitzungsrotation und echte 401/403 ohne Berechtigungsumgehung. Reale D0-Qualification mit HTTPS, Migration, Neustart, Widerruf und Restore bleibt vor Abschluss von #422 erforderlich. Principals, Rollen, Credential-Version, Session-/Tokenhashes, Instanz-UUID und Widerrufe liegen im vorhandenen SQLite-State. Sichere Mutationen schreiten über dieselbe Authority-Epoch und denselben Witness fort. Der Browser erhält keine Rohsession im Storage; Automation erhält nur die explizite Token-Permissionmenge.

Codefundstelle `LocalIdentityService` (`samuel/adapters/auth/local.py:116`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-local-dashboard-identity--lokaler-dashboard-identity-provider-mit-explizitem-cutover)

<a id="ops-health-readiness-separation"></a>

### Passive instanzgebundene Health-, Readiness- und Qualification-Projektion (OPS-HEALTH-READINESS-SEPARATION)

**Passive instanzgebundene Health-, Readiness- und Qualification-Projektion.** HealthCheckCommand bewahrt healthy, critical und checks und schreibt zusätzlich technische Gesundheit sowie Workflow-Readiness in run_projections. Doctor und audit verify schreiben eigene instanz- und zeitgebundene, digestierte Fachbefunde. Dashboard-Health und Viewerstatus lesen nur diese bereinigte Projektion; der aktive Self-Check bleibt permission-gebunden.

**Bei fehlenden Daten oder Fehlern.** Fehlende Evidence ist not_checked, fremde Restore-Instanz oder ein Alter über 3600 Sekunden ist stale. Fehlender Auditkey oder fehlende/rotierte Logs überschreiben keinen früheren Integritätsfehler. Nur ein erfolgreicher aktueller Fach-Recheck löst ihn unter Bindung des vorherigen Digests auf. Projectionfehler bleiben sichtbar und nicht blockierend.

**Aussage des Ergebnisses.** Restart-/Restore-/TTL-/Missing-Data-/Resolutiontests, Audit- und Doctor-CLI-Tests, aktive Health-Handler-Tests sowie HTTP-Tests ohne passiven SCM-Zugriff. Reale Betriebs-, Restore-, Integritäts- und Permission-Qualification auf D0 bleibt vor Abschluss von #693 erforderlich. Jeder Datensatz bindet Projektionsart, Ergebnis, State-Instanz, UTC-Prüfzeit, begrenzte Zusammenfassung und Evidence-Digest. Die Projektion erteilt keine Gate-, Workflow-, Resume-, Merge- oder Releaseauthority.

Codefundstelle `snapshot` (`samuel/core/health_projection.py:102`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-health-readiness-separation--passive-instanzgebundene-health--readiness--und-qualification-projektion)

<a id="ops-gitea-publisher-boundary"></a>

### Dedizierter persönlicher Gitea-Publisher mit create-only Postcondition (OPS-GITEA-PUBLISHER-BOUNDARY)

**Dedizierter persönlicher Gitea-Publisher mit create-only Postcondition.** Der Preflight liest ausschließlich SAMUEL_OCI_PUBLISHER_TOKEN, weist über Giteas aktuelle Tokenmetadaten Identität und write:package ohne weitere Write-Scopes nach, prüft persönlichen Owner-Read und Tagabwesenheit und meldet dieselbe Credential temporär am Docker-Client an. Publish bindet Releasehost und Image, führt keinen Probepush oder Credentialfallback aus und verifiziert nach dem einmaligen Push das Digest. Bei Angabe beider Prüfdigests übernimmt Publish die anhand des Schema-1-Manifests geprüften Distributionsdateien und das lokale Image per vollständiger ID. Der Konfigurationsdigest des Registry-Manifests und die ID des abgerufenen Images müssen mit der geprüften ID übereinstimmen. Der explizite Recoverypfad fordert nur einen bereits vorhandenen Tag ab, prüft genau einen Digest, Identität, Runtime und frischen Smoke und materialisiert erst dann das Manifest; er enthält keine Publishmutation.

**Bei fehlenden Daten oder Fehlern.** Fehlende, mit SCM_TOKEN identische, breiter beschreibbare oder nicht dem persönlichen Owner zugehörige Credentials blockieren. Unbelegtes Read oder Tagabwesenheit blockiert. Ein fehlgeschlagener Push wird genau einmal read-only nachgeprüft; ein vorhandener oder weiterhin unklarer Tag wird weder gelöscht, überschrieben noch automatisch erneut gepusht. Fehlende Partnerparameter, ungeprüfte Dateien und Digestabweichungen sperren die gebundene Veröffentlichung oder Wiederaufnahme. Recovery blockiert bei fehlendem, mehrdeutigem, bereits gebundenem oder identitätsabweichendem Zustand ohne Mutation.

**Aussage des Ergebnisses.** Strukturierte Preflight-Ausgabe mit getrennten Identity-, Credential-Separation-, Scope-, Owner-Read-, Writequalification- und Tagabsenzbefunden sowie Publish-Postcondition. Reale Credential-/Host-/Publishqualification bleibt für #759 offen. Bindet Provideridentität, accountweiten Package-Scope, persönlichen Owner, kontrollierte Releasehost-ID, konkretes Image-Repository und exakten create-only Tag. Der Provider-Scope ist ausdrücklich keine technische Einzelimage-Isolation.

Codefundstelle `publisher_preflight` (`tools/container_release.py:782`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-gitea-publisher-boundary--dedizierter-persönlicher-gitea-publisher-mit-create-only-postcondition)

<a id="advisory-model-cost-pareto"></a>

### Taskbezogene Überqualifiziert-Klassifikation und optionaler Pareto-Kostenhinweis (ADVISORY-MODEL-COST-PARETO)

**Taskbezogene Überqualifiziert-Klassifikation und optionaler Pareto-Kostenhinweis.** Jeder Task konfiguriert cost_advisory_enabled und overqualification_margin_ratio im bestehenden Dashboard-Taskblock; ausgeliefert sind true und 0,20. get_model_suitability verwendet ausschließlich Taskindex, Schwelle und relative Marge. Ein Hinweis entsteht nur aus derselben frischen Cache-/Benchmarkgeneration, gleicher Schwelle, geeigneter Alternative, positiven Prompt-/Completionpreisen ohne Zusatzkomponenten und strikter Pareto-Dominanz. Mehrere Kandidaten werden reproduzierbar nach kanonischer Modell-ID präsentiert.

**Bei fehlenden Daten oder Fehlern.** no_data, below_threshold, deaktivierter Hinweis, alte oder inkompatible Cachegeneration, abweichende Benchmarkquelle, Null-/fehlende Preise, zusätzliche Preiskomponenten und kreuzende Preisachsen liefern keinen Alternativvorschlag. Auswahl und Routing bleiben unverändert.

**Aussage des Ergebnisses.** Unit-/API-/Dashboard-/Configtests für geeignet, unterqualifiziert, überqualifiziert, no_data, Pareto, Kreuzpreise, Zusatzkosten, Schema-/Freshnessdrift, Disable und Konfigurationsvalidierung. Reale aktuelle OpenRouter-Preis-/Benchmarkqualification bleibt für #454 offen. Bindet Task, taskbezogenen Benchmarkindex, explizite Schwelle, relative Marge, Cachegeneration, Benchmarkquelle, ausgewähltes Modell sowie beide Preispaare. Die Modell-ID-Sortierung ist nur Präsentations-Tie-Break und keine Preisaggregation.

Codefundstelle `get_model_cost_advisory` (`samuel/adapters/llm/costs.py:625`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#advisory-model-cost-pareto--taskbezogene-überqualifiziert-klassifikation-und-optionaler-pareto-kostenhinweis)

<a id="input-bound-clarification"></a>

### Revisionsgebundener Planning-Klärungsdialog (INPUT-BOUND-CLARIFICATION)

**Revisionsgebundener Planning-Klärungsdialog.** Ein deterministischer Readiness-Check erkennt nur leere/ungültige Quellen, explizite offene Marker und beweisbare GREP/GREP:NOT-Widersprüche. Bei Klärungsbedarf persistiert SQLite-Schema v10 höchstens zwei Serienrunden mit je drei Fragen, expliziter endlicher Operatorfrist, Source-Snapshot- und #549-Budgetbindung. Antwort-ID, Body-Digest, Akteur und Kommentarrevision werden vor Planning, Approval und Implementation erneut gelesen. Die sichtbare Basis wird Acceptance Contract v3. Automatische Profile wechseln nur für diesen Contract auf die bestehende menschliche Planapproval; klare Issues behalten PlanValidated -> Implement.

**Bei fehlenden Daten oder Fehlern.** Fehlende Frist, Timeout, zwei erfolglose Runden, doppelte/späte/editierte Antwort, fehlender Kommentar oder Source-Drift erzeugen PlanBlocked/WorkflowAborted ohne partiellen Contract. Nach terminalem Zustand oder Supersession autorisiert nur eine begründete Neuplanung über Dashboard beziehungsweise recovery replan/replan eine neue Serie. Watch pollt nur die bestehende nichtterminale, sourcegebundene Klärungsserie und startet keinen neuen Versuch.

**Aussage des Ergebnisses.** ClarificationRequested/Waiting/Accepted/Superseded, payloadfreie State-Zähler, sichtbare Klärungsbasis im Plan und bestehender menschlicher AcceptanceApproval-Receipt. Repository, Issue, PlanningSourceSnapshot-Digest, Workflow-Budgetzulassung, Serien-/Rundennummer, Frage- und Antwortkommentarrevision sowie der daraus erzeugte exakte Plan-Contract.

Codefundstelle `ClarificationCoordinator` (`samuel/slices/planning/clarification.py:52`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#input-bound-clarification--revisionsgebundener-planning-klärungsdialog)

<a id="ext-public-data-contract"></a>

### Versionierter öffentlicher Extension-Datenvertrag (EXT-PUBLIC-DATA-CONTRACT)

**Versionierter öffentlicher Extension-Datenvertrag.** samuel.extensions validiert geschlossene Capability-, Request-, Result-, Documentation-Policy- und Claim-JSONs für documentation.static_claims 1.0 / documentation.inventory.v1. Der unabhängige Consumer inventarisiert die exakt policygebundenen Markdown-Git-Blobs. Der Produktverifier prüft Repository, exakten Head, Policy, Consumer-Tool, vollständige Coverage, Artefakte und Sensitive-Data-Signale erneut. samuel-documentation übergibt danach nur eine nicht autoritative Metadatenprojektion an denselben Git-Marker-, Non-force-, No-op- und Receiptpfad wie der interne Wiki-Pilot. config/extensions.json bleibt optional, deaktiviert und D08-geschützt.

**Bei fehlenden Daten oder Fehlern.** Duplicate Keys, unbekannte Felder, Typumwandlung, Symlinks, Traversal, übergroße Dateien, inkompatible Versionen, Subject-/Policy-/Tool-/Coverage-/Artefaktdrift sowie Secret- oder Sensitive-Data-Signale werden vor Publikation abgewiesen. Remote-Drift, falscher Marker oder Contentdigest und konkurrierender Fortschritt blockieren ohne Force-Push. Optional absent bleibt ohne Corewirkung; Required absent, disabled oder incompatible liefert einen blockierenden Auflösungsstatus und Exit1 bei samuel-extension status. Die separat aufgerufene samuel-documentation-CLI liest config/extensions.json nicht; ein externer Ausführungspfad muss den Status ausdrücklich vor der Aktion prüfen.

**Aussage des Ergebnisses.** Paketierte JSON Schemas, samuel-extension und samuel-documentation, D08-geschützter Dashboard-/REST-Pfad; unabhängiger credentialfreier Apache-2.0-Consumer558beeaef. Eigene reale öffentliche D20-Policymatrix und D21-Gitea-Wiki-Publish/No-op/Receipt-Reconcile/Drift-/Marker-/Credentialnegativmatrix am veröffentlichten v2.0.0a25-OCI-Digestdc5b3272 PASS05.10.2026, #636/#639. Datierte enge advisory Qualification; kein Golden-/D0-/Sandboxclaim. Capability-ID und Contractversion, kanonisches Repository owner/name, vollständiger Git-Head, Claimfamilie, Policy- und Consumer-Tooldigest, exakte sortierte Markdown-Coverage, Request-ID/-Digest sowie Pfad, Byteanzahl, Medientyp und SHA-256 jedes Contract- und Dokumentartefakts.

Codefundstelle `main` (`samuel/documentation_cli.py:33`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ext-public-data-contract--versionierter-öffentlicher-extension-datenvertrag)

<a id="ops-scm-permission-diagnostics"></a>

### Operationenbezogene SCM-Berechtigungsdiagnose (OPS-SCM-PERMISSION-DIAGNOSTICS)

**Operationenbezogene SCM-Berechtigungsdiagnose.** Gemeinsames scm-permission.v1 in SCM-Logs, Dashboard, Doctor und Setup. ACCESS_CONFIRMED bestätigt nur die konkrete Operation; 401/403 fordert eine rollenbezogene Operatorprüfung. Nur der bereits vorhandene Gitea-Guard erzeugt UNEXPECTED_PRIVILEGE_ESCALATION_REQUEST vor Netzwerkzugriff. API-Fehler verwenden den bestehenden DiagnosticRaised-Pfad und seine Korrelation. Keine neuen Providerprobes oder globalen Berechtigungsfreigaben.

**Bei fehlenden Daten oder Fehlern.** 404, Transportfehler und unbrauchbare Probeantworten bleiben UNKNOWN. required_permission bleibt unknown; overall_permissions bleibt not_checked. Bestehende Doctor-/Release-/Workflowentscheidungen und Retryregeln bleiben erhalten.

**Aussage des Ergebnisses.** API-Transportmatrix, Gitea-Guards vor Netzwerkzugriff, Credentialtrennung, Doctor-/Setup-/Dashboardregressionen und ausgeliefertes JavaScript/HTTP. Reale Rollen-/Endpoint-/Scopeabnahme bleibt in #962/#994. Konfigurierter Credentialzweck, einzelne Operation, begrenzte Method-/Routenschablone und HTTP-Status. Audit übernimmt vorhandene Issue-/Workflow-Korrelation und Ereigniszeit; keine neuen Identitäts-/Scopeprobes oder übertragbare READY-Evidence.

Codefundstelle `PermissionDiagnostic` (`samuel/core/permission_diagnostics.py:94`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-scm-permission-diagnostics--operationenbezogene-scm-berechtigungsdiagnose)

<a id="ops-webhook-diagnostics"></a>

### Passive Webhook-Diagnose ohne neue Startsperre (OPS-WEBHOOK-DIAGNOSTICS)

**Passive Webhook-Diagnose ohne neue Startsperre.** Dashboard-GET liest nur flüchtige Prozessbeobachtungen. Expliziter POST bzw. doctor --webhook liest Hook-Metadaten über bestehende Clients und Credentials. Kein Testdispatch oder SCM-Schreibaufruf. Native Zustellung bleibt not_proven, auch nach synthetischem Signatur-PASS.

**Bei fehlenden Daten oder Fehlern.** Fehlende, verweigerte oder malformed Reads bleiben unbekannt/abgewiesen; alte oder zukünftige Beobachtungen stale. Keine neue Startsperre, kein neuer Doctor-Exitcode und keine geänderte Qualificationprojektion.

**Aussage des Ergebnisses.** Unit-/Transport-/HTTP-/JavaScriptregressionen und unveränderte Doctorwirkung. Native externe Zustellung, tatsächliche Netz-/TLS-/Allowlistkonfiguration und Gesamtinstallation bleiben #962/#994. Konfigurierter Provider und beim Serverstart gebundenes SCM-Ziel/Credential; Beobachtungen nur im aktuellen Prozess und höchstens eine Stunde. Stufen können unterschiedliche Requests betreffen; kein providerseitiger Deliveryabgleich.

Codefundstelle `build_webhook_report` (`samuel/core/webhook_diagnostics.py:127`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-webhook-diagnostics--passive-webhook-diagnose-ohne-neue-startsperre)

<a id="ops-system-diagnostics"></a>

### Gemeinsame passive Betriebsdiagnose (OPS-SYSTEM-DIAGNOSTICS)

**Gemeinsame passive Betriebsdiagnose.** READ_DIAGNOSTICS-GET komponiert vorhandene Health-/Readiness-/Doctor-/Auditprojektionen, aktuelle Projekt-/Konfigbindung und Webhookdiagnose. Kein Gesamtstatus; vier Einzelergebnisarten. Keine aktive Probe aus der Übersicht.

**Bei fehlenden Daten oder Fehlern.** Fehlende/alte/fremdinstanzgebundene Evidence UNKNOWN; vergangene Fehler bleiben sichtbar. Konfigdrift und Auditfallback sind eingeschränkt. Start-/CLI-Exit-/Qualificationverträge bleiben unverändert.

**Aussage des Ergebnisses.** Negative State-/SCM-/LLM-/Runner-/Audit-/Drift-/TTL-/Restoretests, echte HTTP-Testinstanz ohne Provider-/Commandwirkung, Rollenregression und ausgeführtes JavaScript. Reale gemeinsame Installation/Bedienabnahme bleibt #962/#994. Vorhandene Fachquellen: State-Instanz und eine Stunde für persistierte Projektionen, aktueller lokaler Konfig-/Projektvergleich und flüchtige providergebundene Webhookbeobachtungen. Keine neue Configbindung alter Evidence.

Codefundstelle `get_system_diagnostics` (`samuel/slices/dashboard/data.py:3900`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ops-system-diagnostics--gemeinsame-passive-betriebsdiagnose)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#governance-controls-nachschlagen) |
