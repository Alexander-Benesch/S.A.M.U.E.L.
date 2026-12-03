# Konfigurationsquellen und Vorrangregeln

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Konfigurationsquellen und Vorrangregeln**
<!-- /Pfadanzeige -->

Zuerst Betriebsmodus und tatsächlich verwendete Konfigurationswurzel feststellen. Für eine Aussage über einen Lauf zählen die wirksamen Werte und Bindungen. Eine Anzeige des gespeicherten Dateiinhalts kann sich davon unterscheiden.

## Dateien und Zuständigkeiten

| Datei | Loader, Schema oder zuständige Komponente | Zweck |
|-------|-------------------------------------|-------|
| `.env` | – | SCM-Token, LLM-Keys, `SAMUEL_API_KEY`, `SLICE_HMAC_KEY` |
| `.env.agent` | – | Self-Mode-Override (laden mit `override=True`) |
| `config/agent.json` | JSON-Konfiguration, Abschnitt `agent` | Modus, Polling, Datenverzeichnis, Logging, Context, Planning-Klärungsfrist, Workspace-/Quarantäne-/Signing-/Resumeparameter und Sequence-Validator |
| `config/llm.json` | JSON-Konfiguration, Abschnitt `llm` | Laufzeit-Default, Provider-Modelle und geordnete Fallback-Kette |
| `config/llm/defaults.json` | – | Per-Task-Routing, Token-/Temperaturwerte, Prompts und Schedules |
| `config/llm/providers.json` | – | Provider-Katalog, Key-/URL-Metadaten (kein konkurrierender Laufzeit-Default) |
| `config/auth.json` | `AuthRuntimeConfig` in `adapters/api/auth.py` | Genau ein Legacy-/Local-Identity-Zugriffsmodus; sichere Cookies, absolute/idle Sessionfrist, Reauthfrist und Loginlimit |
| `config/compliance.json` | Operatorpersistenz, Consumer `core/ai_act.py` | Gespeicherte Deployment-Risikoklasse; `SAMUEL_RISK_CLASS` hat Vorrang, keine Rechtsqualification |
| `config/path_risk.json` | Adaptervalidierung | Pfadklassen und block/warn; fehlt es, greift bestehender Gate-7-Fallback |
| `config/gates.self.json`, `config/gates.audit.json` | `GatesConfigSchema` | Profilabhängige Pflicht-, optionale und deaktivierte Gates für Self und Audit. |
| `config/gates.json` | `GatesConfigSchema` | Required/Optional/Disabled Gates |
| `config/eval.json` | `EvalSchema` | passive Scoring-Gewichte sowie Control-Plane-Runner-Policy (`test_policy_version`, `test_cmd`, `test_timeout`) |
| `config/execution.json` | versionierter Adaptervertrag | Standardmäßig deaktivierter Gitea-Execution-Provider; Trustprofil, Workflow-/Tool-/Environment-Digests, Artifact- und Freshnessgrenzen sowie Name der separaten Integritätsschlüsselvariable; Platzhalterdigests verhindern eine Aktivierung |
| `config/extensions.json` | `samuel.extensions.ExtensionConfiguration` | Beim Start gelesene, standardmäßig deaktivierte Operatorwahl für den öffentlichen Documentation-Datenconsumer; kein Runtime-Override oder Hot Reload |
| `config/architecture.json` | `code_generators` liefert die konfigurierten Generator-Ausgabepfade für die Symbolauflösung | Rollen + Expansion-Scopes für Context Builder und ContractScope Gate 7b; Bestandteil des Policy-Digests |
| `config/hooks.json` | strikt validiert | Self-Preflight-Zuordnung bekannter `IQualityCheck`-Implementierungen pro Extension; unbekannte Werte stoppen den Start |
| `config/audit.json` | `AuditSchema` | Sink-Type (jsonl), Pfad, Rotation |
| `config/notifications.json` | – | Slack/Teams/Webhook |
| `config/privacy.json` | Datenschutzkonfiguration im Privacy-Slice | PII-Scrubber, DSGVO-Drittland-Transfer, Retention |
| `config/repo_patterns.json` | – | Erwartete Event-Sequenzen pro Repo-Typ |
| `config/labels.json` | – | Workflow-/Risk-/Scope-Labels (`samuel setup-labels`) |
| `config/features.json` | – | [Voreinstellungen der Funktionsschalter](feature-defaults.md) |
| `config/workflows/*.json` | – | 7 Workflow-Definitionen |

## Lokale Anmeldung und Sitzungsdauer

Für das lokale Dashboardkonto laufen zwei Uhren. Nach einer halben Stunde ohne Aktivität verlangt die ausgelieferte Einstellung eine neue Anmeldung. Eine aktive Sitzung kann weiterhin gültig sein, während eine sensible Aktion bereits eine erneute Bestätigung des Passworts verlangt. Welche Einstellung maßgeblich ist, hängt von der angeforderten Handlung ab.

| Feld in `config/auth.json` | Vorgabe | Wirkung im lokalen Zugriffsmodus |
| --- | ---: | --- |
| `session_idle_seconds` | 1800 s | Frist seit der letzten Sitzungsaktivität. |
| `session_absolute_seconds` | 28800 s | Gesamtlaufzeit der Sitzung, auch bei fortgesetzter Nutzung. |
| `fresh_auth_seconds` | 300 s | Zeitraum, in dem die Authentisierung für geschützte Handlungen als frisch gilt. Bei entsprechender Aufforderung das Passwort erneut bestätigen. |
| `login_attempts` | 5 | Nach fünf fehlgeschlagenen Versuchen greift die Begrenzung für den betreffenden Anmeldeschlüssel. |
| `login_window_seconds` | 300 s | Beobachtungsfenster der Anmeldebegrenzung. Bei begrenzter Anmeldung das Zeitfenster und die Zugangsdaten prüfen. |

Die Werte sind positive ganze Zahlen. Die Laufzeit liest die Auth-Konfiguration beim Aufbau des Dienstes. Für Modellaufrufe gelten eigene [Wiederholungs- und Sperrfristen](../operations/modellbetrieb.md#providerfehler-und-ersatzrouten). Für die Projektanbindung sind [SCM-Zertifikate](../operations/project.md#ein-scm-mit-interner-zertifizierungsstelle-anbinden) und für neue Aufträge die [Speichergrenzen des Arbeitsbereichs](../operations/diagnostics.md#wenn-der-worker-keinen-neuen-arbeitsbereich-anlegen-kann) maßgeblich.

## Prioritäten lesen

Bei Modellrouten gilt ein aktives Aufgabenzeitfenster vor der regulären Aufgabenroute. Ein passender Umgebungswert kann den globalen Anbieter aus der Datei übersteuern. Für Prompts gilt je benanntem Prompt die lesbare Modell-, Anbieter-, allgemeine Betreiber- und schließlich Paketfassung. Der Taskeditor zeigt die wirksame Herkunft. Für Geheimnisse den vorgesehenen lokalen Secretweg verwenden. [LLM-Quellen und Vorrang](../operations/quellen/agent-configuration-reference.md#configquelle-und-tatsächlich-gewählte-route)

## Felder und Werte nachschlagen

Die [technische Konfigurationsreferenz](quellen/readme-technical.md#19-konfigurations-dateien) enthält Felder und Beispiele. Die Konfigurationsmodelle (`samuel/core/config.py`) definieren die typisierten Felder. Die ausgelieferten Dateien (`config`) bestimmen die konkreten Defaults des Stands. Gateprofile und AC-Tags stehen in der [Laufzeitreferenz](quellen/runtime-reference.md). Für HTTP-Schreibwege gelten zusätzlich die [Berechtigungen](api.md) und für den Betrieb der [Aktivierungsablauf](../operations/configuration.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#konfigurationsquellen-und-vorrangregeln) |
