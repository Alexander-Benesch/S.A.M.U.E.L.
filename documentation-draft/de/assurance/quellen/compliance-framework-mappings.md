# Compliance-Framework-Mappings und CRA

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Prüfungen und Nachweise](../index.md) → [Kontroll- und Prüfreferenzen](index.md) → **Compliance-Framework-Mappings und CRA**
<!-- /Pfadanzeige -->

<!-- Originaldatei: docs/COMPLIANCE_FRAMEWORK_MAPPINGS.md -->

Originalquelle: `docs/COMPLIANCE_FRAMEWORK_MAPPINGS.md`.

Ausgangspunkt ist ein technischer Nachweis, etwa ein aufgezeichnetes Prüfergebnis. Die Zuordnung zeigt, für welches Thema dieser Nachweis relevant sein kann. Für den eigenen Prüfbericht sind zusätzlich die verwendete Mappingversion, der betroffene Lauf und der Umfang der tatsächlichen Prüfung wichtig. [Befunde und ihre Aussagekraft](../security.md)

<!-- Anfang Originaltext -->

## Implementierter Umfang

Stand 06.10.2026, Issue #873: CRA ist als **advisory Mapping** zu vorhandenen
technischen Controls verfügbar. OWASP, AI Act, GDPR und CRA verwenden den
package-relativen Loader in `samuel/core/compliance_mapping.py`. Die bisherige
OWASP-/AI-Act-API und ihre Kategorie-/Artikel-IDs bleiben erhalten. Die
GDPR-Definition beschreibt vorhandene Privacy-Mechanismen; sie ersetzt diese
nicht. Das Dashboard zeigt die vier Definitionsversionen, Mappingversionen,
Digests und Controls über die vorhandene Compliance-Legend-API.

Das ist der Umfang der heutigen OWASP-/AI-Act-Zuordnung, **kein vollständiger
aktiver Framework-Pack-/Policy-Vertrag**. Eine Eventzuordnung ist weder eine
Prüfung der referenzierten Evidence noch ein ALLOW/REVIEW/BLOCK-Entscheid.
Keine neue Runtime-, Gate-, Authority-, Release- oder Default-Policy wird
aktiviert. Der CRA-Inhalt bewirkt keine zusätzlichen Pflichten im Workflow.
Die unveränderten Privacy-, Attribution- und Security-Invarianten gelten
weiterhin unabhängig von dieser beschreibenden Framework-Schicht.

## Definition und Verwendung

Die JSON-Dateien unter `samuel/core/compliance/` reisen als Package-Data mit.
Jede Definition besitzt Framework-ID, Framework-Version, Mapping-Version,
Primärquelle, Controls, Eventmappings und optionale Kategorie-Fallbacks. Die
Mappingidentität bindet einen kanonischen SHA-256-Digest der ganzen Definition;
auch geänderter Inhalt unter derselben Versionsnummer erhält einen anderen
Digest. Control-/Versionsänderungen brauchen keinen neuen Core-Codepfad.

Die generische Mappingfunktion kann von einem expliziten Consumer verwendet
werden:

```python
from samuel.core.compliance_mapping import COMPLIANCE_DIR, load_mapping

mapping = load_mapping(COMPLIANCE_DIR / "cra.json")
annotation = mapping.annotate(
    scope="example/release-1",
    selected_scopes=("example/release-1",),
    evidence_id="existing-observation-id",
    category="eval",
    event="test_run",
)
```

Ohne exakte Scopeauswahl entsteht keine Annotation. Ein Scopepräfix oder die
Auswahl eines anderen Frameworks aktiviert sie nicht. Der Consumer übergibt
die vorhandene Evidenceidentität; der Mapper kopiert und bewertet deren
Payload nicht. Dieselbe Evidence kann mehrere Frameworkzuordnungen erhalten.
Fehlende oder fehlerhafte ausgewählte Definitionen werden vor einer Annotation
abgelehnt. Ein ungültiges optionales Pack wird im Dashboard als ungültig
angezeigt und beschädigt keine anderen Frameworkanzeigen.

Eine historische Annotation muss zusammen mit ihrer vollständigen Mapping-
identität gespeichert werden. Die zurückgegebenen Werte und das geladene
Mapping sind immutable Snapshots; später geladene Definitionen ändern sie
nicht. Vorhandene historische OWASP-/AI-Act-Records werden nicht rückwirkend
mit CRA annotiert. Diese API führt **keinen neuen persistenten Store** ein.

## CRA-Bezug und Grenzen

Primärquelle: [Verordnung (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).
Der technische Querverweis umfasst Risikoanalyse, sichere Entwicklung,
Schwachstellenbehandlung, Tests, Komponenten-/SBOM-Evidence, Updates,
technische Dokumentation und Meldungen. Die konkreten Referenzen stehen in
`cra.json`. Nicht vorhandene SBOM-, Incident- oder Prozessnachweise werden
nicht aus einem Test- oder Mergeevent erfunden. Externe Werkzeuge und
Betreiber liefern diese Nachweise. Anwendungsbereich, Meldungserfüllung,
Konformitätsbewertung und rechtliche Compliance sind keine Mappergebnisse.

## Architekturprüfung A–D

| Bereich / Quellpfad | Klasse | Befund und Behandlung |
|---|---|---|
| Package-JSON und Event-/Kategorie-Mappings (`core/compliance/`) | A | Deklarative Daten, austauschbare Controls und Versionen; generische normalisierte Mapping-API. |
| Separate Dateileser in `core/owasp.py`, `core/ai_act.py` | B → verbessert | Gemeinsamer Loader; Legacy-Fassaden erhalten ihre bestehenden öffentlichen Maps, Descriptions und Risk-Class-Funktionen. |
| Auditbridge und `audit_trail/handler.py`, `core/types.py`, Auditquery/-Persistenz | B | Historische `owasp_risk`-Felder bleiben kompatibel. Noch keine generische persistierte Pack-/Policy-/Scopebindung; neue API-Annotationen allein ersetzen sie nicht. |
| `adapters/audit/sarif.py`, `async_sink.py`, `upcasters.py` | B | OWASP-Finding-/Prioritäts- und Legacyprojektionen bleiben frameworkbezogen. Keine neue CRA-Findingklassifikation, Schemaänderung oder Umdeutung alter Logs. |
| Dashboard-Legend und Compliance-Tab | B → verbessert | Gemeinsame Mappingidentitäten und Tabellen; bestehende OWASP-/AI-Act-Felder und Risk-Class-UI bleiben kompatibel. Andere Audit-/Securityansichten behalten Legacyspalten. |
| Gate-/Webhook-/Budgetdiagnosen (`pr_gates/gates.py`, `api/webhooks.py`, `llm/workflow_budget.py`) | B | Direkte OWASP-Codes sind Diagnosemetadaten. Keine CRA-Verzweigung oder neue Entscheidungsregel; weitere Entkopplung wäre eine eigenständige kompatible Projektionsänderung. |
| AI-Act-Risikoklasse und `core/attribution.py` | D | Ausdrücklich bestehender Attributionvertrag #270/#373/#374; ein deaktiviertes Mapping darf verpflichtende Audit-/Human-/Attributiongrenzen nicht abschalten. Rechtliche Aussage des Gesamtdeployments bleibt separat. |
| Privacy-Sanitizer, Transfer-/Retentionregeln | D | Bestehende Datenschutz-/Security-Invarianten; kein austauschbares Framework darf sie implizit entfernen. Retention bleibt zweck-/rollen-/configgebunden. |
| Policy/Authority, Execution Conformance, Release Lineage | A für den neuen Inhalt | CRA registriert keine Subscriber/Gates und importiert diese Entscheider nicht; vorhandene generische Evidence-/Subject-/Release-Primitiven werden nur referenziert. |
| Eventcoverage und Legacy-ID-/Key-Tests | D/B | Bisherige Coverage ist weiter erforderlich; neue normalisierte API erhält zusätzlich Shape-, Versions-, Scope- und Fehlertests. Keine stillschweigende Migration der Legacy-Taxonomie. |

Keine notwendige Security-Invariante wird zur optischen Vereinfachung entfernt.
Der Scan umfasst Core, API, Audit/Persistenz, Reports, Dashboard, Gates und
Tests; der gemeinsame Loader allein beweist keine vollständige Entkopplung.
Die verbleibenden B-Kopplungen und die aktive Packgrenze sind sichtbar.

## Nachweise und offener Vollscope von #873

Die gezielten Regressionen in `tests/test_compliance_mapping.py` prüfen alle
bestehenden exakten OWASP-/AI-Act-Mappings und Fallbacks, Version-/Inhaltswechsel,
historische Identitäten, gemeinsame Evidence, exakte Scopeauswahl und fehlende
Auswahl sowie ungültige Definitionen und isolierte Dashboardfehler (einschließlich
ungültiger UTF-8-Dateien und nicht kodierbarer Unicodewerte). Bestehende
Eventcoverage-, Audit-, Privacy-, Policy-, Gate-, Dashboard- und Volltests
bleiben erforderlich. Kein neuer rechtlicher oder realer Workflow-PASS.

Für den ursprünglichen vollständigen #873-Scope fehlen weiterhin der
beschlossene aktive Pack-/Policy-Vertrag und dessen eigene Runtimeabnahme:
welche bestehenden Policies einen Packscope konsumieren, welche Evidence
Pflicht ist und wie Pack-/Policy-/Scopeversionen im vorhandenen Authority-/
Auditmodell persisted werden. ALLOW/REVIEW/BLOCK, historische Reports,
Installationen ohne Packkonfiguration und aktive Fehlermappings benötigen
anschließend ihre vollständige Consumerregression. #873 bleibt daher mit
seinem Vollscope offen; diese advisory Umsetzung ist kein stiller Vollabschluss.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Sicherheitsbefunde, externe Scanner und Compliance](../security.md)

## Eine Kennung aus dem Prüfbericht nachschlagen

Ein Prüfer liest etwa `security-tests` in einer CRA-Zuordnung. Für die Aussagekraft braucht er das ursprüngliche Ereignis: `eval / test_run` bezeichnet einen Testlauf, `eval / test_passed` dessen positiven Befund. Beide können dieselbe CRA-Kennung tragen. Im Prüfbericht daher die Evidence-ID, den Geltungsbereich und die Identität des Mappings mit Version und Digest festhalten. Ob der Befund für den fraglichen Commit und die anstehende Entscheidung gilt, ergibt sich aus den Nachweisen dieses Laufs.

Die Tabellen geben die ausgelieferten Definitionen (Mappingversion `1.0.0`) wieder. In der rechten Spalte steht jeweils ein vorhandenes Beispiel für die Zuordnung von Kategorie und Ereignis. Eine definierte Kennung kann auch ohne direkte Ereignisregel vorhanden sein. Bei OWASP und AI Act gibt es zusätzlich kategoriebasierte Ersatzzuordnungen. Der generische Consumer für DSGVO und CRA annotiert nur einen ausdrücklich ausgewählten Geltungsbereich.

### OWASP für agentische Systeme

| Kennung | Bedeutung im Produkt | Beispiel eines gebundenen Ereignisses |
| --- | --- | --- |
| `ASI01` | Manipuliertes Auftragsziel (`agent_goal_hijack`) | `workflow / approval_found` |
| `ASI02` | Missbräuchliche Werkzeugnutzung (`tool_misuse`) | `scm / pr_exists` |
| `ASI03` | Missbrauch von Identität oder Berechtigungen (`identity_privilege_abuse`) | `workflow / resume_clear` |
| `ASI04` | Risiken in der Lieferkette (`agentic_supply_chain`) | `state / authority_reconcile_required` |
| `ASI05` | Unerwartete Codeausführung (`unexpected_code_execution`) | `workflow / step_bypassed` |
| `ASI06` | Manipulierter Modellkontext oder Speicher (`memory_context_poisoning`) | Keine direkte Ereignisregel |
| `ASI07` | Unsichere Kommunikation zwischen Agenten (`insecure_inter_agent`) | Keine direkte Ereignisregel |
| `ASI08` | Sich fortpflanzende Fehler (`cascading_failures`) | `guard / plan_pre_check` |
| `ASI09` | Missbrauch menschlichen Vertrauens (`human_agent_trust_exploitation`) | `routing / routing` |
| `ASI10` | Eigenmächtig handelnde Agenten (`rogue_agents`) | Keine direkte Ereignisregel |

### DSGVO (GDPR)

| Kennung | Bedeutung im Produkt | Beispiel eines gebundenen Ereignisses |
| --- | --- | --- |
| `data-minimisation` | Datenminimierung; bestehende Privacy-Sanitizer (Art. 5(1)(c)) | `llm / llm_call` |
| `security-of-processing` | Schutz der Verarbeitung; vorhandene Security- und Auditgrenzen (Art. 32) | `guard / quality_check` |

### Cyber Resilience Act (CRA)

| Kennung | Bedeutung im Produkt | Beispiel eines gebundenen Ereignisses |
| --- | --- | --- |
| `risk-assessment` | Risikoanalyse und gebundene technische Bewertung (Art. 13(2); Annex I, Part I(1)) | Keine direkte Ereignisregel |
| `secure-development` | Sichere Entwicklungs- und Ausführungsgrenzen (Annex I, Part I(2)) | `guard / quality_check` |
| `vulnerability-handling` | Schwachstellenbehandlung und koordinierte Offenlegung (Annex I, Part II(2),(4),(5),(6)) | Keine direkte Ereignisregel |
| `security-tests` | Sicherheitstests und Reviews (Annex I, Part II(3)) | `eval / test_run` |
| `dependency-inventory` | Komponenten- und Abhängigkeitsinventar einschließlich SBOM (Annex I, Part II(1)) | Keine direkte Ereignisregel |
| `security-updates` | Sicherheitsupdates und gebundene Release-Herkunft (Annex I, Part II(7),(8)) | `scm / pr_merge` |
| `technical-documentation` | Technische Dokumentation und Versionsnachweis (Art. 31; Annex VII) | Keine direkte Ereignisregel |
| `vulnerability-reporting` | Meldung von Schwachstellen und Sicherheitsvorfällen (Art. 14) | Keine direkte Ereignisregel |

### EU-KI-Verordnung (AI Act)

| Kennung | Bedeutung im Produkt | Beispiel eines gebundenen Ereignisses |
| --- | --- | --- |
| `Art. 12` | Protokollierung | `eval / test_run` |
| `Art. 13` | Transparenz für Nutzer | `eval / ac_verify` |
| `Art. 14` | Menschliche Aufsicht | `eval / ac_manual_pending` |
| `Art. 15` | Robustheit und Cybersicherheit | `eval / test_passed` |
| `Art. 50` | Kennzeichnung von KI-Inhalten | `llm / llm_call` |

<details>

<summary>Alle ausgelieferten Ereignisregeln und Kategorie-Zuordnungen nachschlagen</summary>

Für eine konkrete Meldung zuerst nach Kategorie und Ereignis suchen. Nur wenn dafür kein genauer Treffer vorliegt, kommt die Ersatzzuordnung der Kategorie zum Zug. Ein Gedankenstrich bedeutet, dass keine solche Regel hinterlegt ist.

**OWASP**

| Kategorie | Ereignis → Kennung | Ersatz für weitere Ereignisse |
| --- | --- | --- |
| `config` | `chat_mode_toggle`, `config_change` → `ASI01` | `ASI01` |
| `context` | `context`, `context_build`, `architecture_context_load`, `plan_context_load` → `ASI09` | `ASI09` |
| `error` | `emergency` → `ASI05` | `ASI05` |
| `eval` | `optimizer_run`, `cause`, `ac_test_pass`, `ac_test_fail`, `ac_verify`, `eval_run`, `eval_fail`, `test_run`, `ast_diff`, `llm_quality_check`, `test_passed`, `test_failed`, `test_timeout`, `ac_verified`, `ac_failed`, `ac_manual_pending`, `score_observed` → `ASI08` | `ASI08` |
| `gates` | `gates_passed` → `ASI01`<br>`subject_invalidated` → `ASI04`<br>`gate_failed` → `ASI05`<br>`gate_evaluation_completed`, `gate_evaluation_unavailable` → `ASI08` | `ASI05` |
| `guard` | `label_hygiene`, `workflow_bypass_blocked`, `scope_creep_detected`, `out_of_scope_diff`, `OutOfScopeDiff` → `ASI01`<br>`security_tamper` → `ASI03`<br>`branch_stale`, `merge_destructive` → `ASI04`<br>`quality_check`, `chat_mode_bypass`, `gate_blocked`, `chat_mode_guard` → `ASI05`<br>`plan_pre_check`, `plan_pre_check_blocked` → `ASI08` | `ASI05` |
| `health` | `doctor_run`, `health_run`, `health_check_fail`, `anomaly_detected` → `ASI08` | `ASI08` |
| `llm` | `llm_call` → `ASI03` | `ASI03` |
| `perf` | – | `ASI08` |
| `plan` | `complexity_warn`, `split_recommended`, `ScopeCreepDetected`, `clarification_requested`, `clarification_waiting`, `clarification_accepted`, `clarification_superseded` → `ASI01` | `ASI01` |
| `quality` | `quality_passed`, `quality_failed` → `ASI08` | `ASI08` |
| `routing` | `routing` → `ASI09` | `ASI09` |
| `scm` | `pr_exists`, `changelog_update`, `patch_apply` → `ASI02`<br>`issue_create`, `issue_close`, `issue_update`, `comment_post`, `label_add`, `label_remove`, `label_swap` → `ASI03`<br>`git_commit`, `git_checkout`, `pr_create`, `pr_merge` → `ASI04` | `ASI04` |
| `security` | `prompt_injection_signal` → `ASI01`<br>`protection_change`, `api_guard_block`, `env_exposure`, `bot_scope_violation` → `ASI03`<br>`secret_shape_signal`, `hook_tamper`, `TamperDetected`, `UnauthorizedChange`, `IntegrityViolation` → `ASI04` | `ASI03` |
| `state` | `authority_reconcile_required` → `ASI04` | – |
| `system` | `self_repair` → `ASI01`<br>`self_check_fatal`, `self_repair_failed`, `self_check_resolved` → `ASI05`<br>`session_start`, `skeleton_build`, `skeleton_update`, `dashboard_generate`, `sequence_extract`, `self_check_complete`, `agent_start`, `session_increment` → `ASI08` | `ASI08` |
| `workflow` | `approval_found`, `agent_start`, `healing_run`, `implement_done`, `resume_save`, `resume_load`, `healing_attempt_started`, `healing_attempt_completed`, `healing_aborted`, `healing_suggested`, `healing_classified`, `plan_replan_rejected`, `plan_revoked` → `ASI01`<br>`resume_clear` → `ASI03`<br>`step_bypassed` → `ASI05` | `ASI01` |

**DSGVO**

| Kategorie | Ereignis → Kennung | Ersatz für weitere Ereignisse |
| --- | --- | --- |
| `guard` | `quality_check` → `security-of-processing` | – |
| `llm` | `llm_call` → `data-minimisation` | – |

**CRA**

| Kategorie | Ereignis → Kennung | Ersatz für weitere Ereignisse |
| --- | --- | --- |
| `eval` | `test_run`, `test_passed` → `security-tests` | – |
| `guard` | `quality_check` → `secure-development` | – |
| `scm` | `pr_merge` → `security-updates` | – |

**AI Act**

| Kategorie | Ereignis → Kennung | Ersatz für weitere Ereignisse |
| --- | --- | --- |
| `config` | `chat_mode_toggle`, `config_change` → `Art. 12` | `Art. 12` |
| `context` | `context`, `context_build`, `architecture_context_load`, `plan_context_load` → `Art. 13` | `Art. 13` |
| `error` | `emergency` → `Art. 12` | `Art. 12` |
| `eval` | `test_run`, `score_observed` → `Art. 12`<br>`ac_verify`, `ac_test_pass`, `ac_test_fail`, `ast_diff`, `ac_verified`, `ac_failed` → `Art. 13`<br>`ac_manual_pending` → `Art. 14`<br>`test_passed`, `test_failed`, `test_timeout`, `eval_run`, `eval_fail`, `llm_quality_check`, `optimizer_run`, `cause` → `Art. 15` | `Art. 15` |
| `gates` | `gate_evaluation_completed`, `gate_evaluation_unavailable` → `Art. 12`<br>`gates_passed`, `gate_failed` → `Art. 14`<br>`subject_invalidated` → `Art. 15` | `Art. 14` |
| `guard` | `branch_stale`, `label_hygiene` → `Art. 12`<br>`chat_mode_bypass`, `gate_blocked`, `merge_destructive`, `chat_mode_guard`, `workflow_bypass_blocked`, `scope_creep_detected`, `out_of_scope_diff`, `OutOfScopeDiff` → `Art. 14`<br>`quality_check`, `security_tamper`, `plan_pre_check`, `plan_pre_check_blocked` → `Art. 15` | `Art. 14` |
| `health` | `doctor_run`, `health_run`, `health_check_fail`, `anomaly_detected` → `Art. 15` | `Art. 15` |
| `llm` | `llm_call` → `Art. 50` | `Art. 50` |
| `perf` | – | `Art. 12` |
| `plan` | `complexity_warn`, `split_recommended`, `ScopeCreepDetected`, `clarification_requested`, `clarification_waiting`, `clarification_accepted`, `clarification_superseded` → `Art. 14` | `Art. 14` |
| `quality` | `quality_passed`, `quality_failed` → `Art. 15` | `Art. 15` |
| `routing` | `routing` → `Art. 13` | `Art. 13` |
| `scm` | `git_commit`, `git_checkout`, `pr_create`, `pr_merge`, `pr_exists`, `changelog_update`, `patch_apply`, `issue_create`, `issue_close`, `issue_update`, `comment_post`, `label_add`, `label_remove`, `label_swap` → `Art. 12` | `Art. 12` |
| `security` | `protection_change`, `bot_scope_violation` → `Art. 14`<br>`api_guard_block`, `prompt_injection_signal`, `secret_shape_signal`, `hook_tamper`, `TamperDetected`, `UnauthorizedChange`, `IntegrityViolation`, `env_exposure` → `Art. 15` | `Art. 15` |
| `state` | `authority_reconcile_required` → `Art. 12` | – |
| `system` | `session_start`, `agent_start`, `session_increment`, `skeleton_build`, `skeleton_update`, `dashboard_generate`, `sequence_extract`, `self_check_complete` → `Art. 12`<br>`self_check_fatal`, `self_repair`, `self_repair_failed`, `self_check_resolved` → `Art. 14` | `Art. 12` |
| `workflow` | `agent_start`, `implement_done`, `resume_save`, `resume_load` → `Art. 12`<br>`healing_run`, `approval_found`, `resume_clear`, `step_bypassed`, `healing_attempt_started`, `healing_attempt_completed`, `healing_aborted`, `healing_suggested`, `healing_classified`, `plan_replan_rejected`, `plan_revoked` → `Art. 14` | `Art. 14` |

</details>

Die vollständigen Ereignis- und Fallbackregeln stehen in den ausgelieferten Dateien `samuel/core/compliance/{owasp,gdpr,cra,ai_act}.json`. Für einen älteren Befund die dort protokollierte Mappingidentität verwenden. [Technischen Befund im SARIF-Export untersuchen](../security.md#eine-sarif-datei-für-die-auswertung-bereitstellen)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#compliance-framework-mappings-und-cra) |
