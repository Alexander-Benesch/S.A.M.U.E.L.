# HTTP-API nach Bedienaufgabe

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **HTTP-API nach Bedienaufgabe**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](../operations/debug.md) · [Technische Gründe](gruende.md)

Methode, Pfad und Zugang bilden zusammen den Bedienvertrag. Für geschützte Daten den für diese Installation eingerichteten Zugang verwenden. Schreiboperationen mit lokaler Sitzung prüfen das CSRF-Token. Nach der Abmeldung oder dem Widerruf erscheint das gewohnte Loginfenster. Die öffentliche HTML-Oberfläche verleiht keine Datenberechtigungen. [Request-/Response-Felder, Fehler und vollständige Endpunktreferenz](quellen/readme-technical.md#18-api-endpoints)

## Aufträge und SCM

| Methode | Pfad | Beschreibung | Permission / Zugang |
|---|---|---|---|
| GET | `/api/v1/issues/{id}/recovery` | Versuch und zulässiges weiteres Vorgehen lesen | `READ_DIAGNOSTICS` |
| POST | `/api/v1/issues/{id}/recovery` | Versuch beenden, ausdrücklich neu planen oder technische Finalisierung anfordern | `RUN_OPERATIONS`; gültige lokale Sitzung mit CSRF-Schutz |
| GET | `/api/v1/dashboard/webhook` | Passive Webhookdiagnose aus dem Prozessspeicher | `READ_DIAGNOSTICS` |
| POST | `/api/v1/dashboard/webhook/read` | Expliziter SCM-Hook-Metadaten-GET; keine Zustellung/Mutation | `RUN_PROVIDER_PROBES` |
| GET | `/api/v1/dashboard/workflow`, `/api/v1/dashboard/workflow/{id}` | Workflowübersicht / issuebezogene Details | `READ_DIAGNOSTICS` |
| POST | `/api/v1/dashboard/watch` | Automatische Verarbeitung von markierten Issues im laufenden Betriebsdashboard aktivieren oder ausschalten. Der Aufruf erwartet `enabled` als booleschen Wert. | `WRITE_CONFIGURATION`, lokale Adminsitzung und CSRF |
| POST | `/api/v1/issues/{id}/plan`, `/api/v1/issues/{id}/implement` | Planning / Implementation anfordern | `RUN_OPERATIONS` |
| POST | `/api/v1/webhook` | SCM-Ereignis entgegennehmen | Separate HMAC-Validierung |

## Status, Diagnose und weitere Zugänge

| Methode | Pfad | Beschreibung | Permission / Zugang |
|---|---|---|---|
| GET | `/`, `/dashboard` | Öffentliche HTML-Shell mit Produktversion | Öffentlich |
| GET | `/api/v1/dashboard/status` | Status, Build und passive Healthprojektion; lokale Actoren erhalten die begrenzte Viewersicht | `VIEW_STATUS` |
| GET | `/api/v1/dashboard/metrics` | Buszählungen, Fehler und Latenzen | `READ_DIAGNOSTICS` |
| GET | `/api/metrics` | Busmetriken als JSON, kein Prometheus-Textformat | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/diagnostics` | Gemeinsame passive Betriebsdiagnose, keine Gesamtfreigabe | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/update` | Passive lokale Updateansicht, keine Release-/SCM-Netzabfrage | `READ_DIAGNOSTICS` |
| POST | `/api/v1/dashboard/update/prepare` | Nur kanonisches `version`-Feld; TUF-Bezug und deklarierter Kompatibilitätscheck, keine Aktivierung | `RUN_OPERATIONS`; bestehender CSRF-Schutz |
| GET | `/api/v1/dashboard/health` | Passive Health-/Readiness-/Qualification-Projektion | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/problems` | Redigierte Problemdiagnosen und gruppierte Vorkommnisse | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/system-report` | Lokaler Dienststand. Mit `diagnostics:read` Versuchsliste und mit `?attempt=<Kennung>` ein begrenzter Auszug. Keine Auditabfrage. | Authentisiert, Versuch nur mit `diagnostics:read` |
| GET | `/api/v1/dashboard/logs` | Begrenzte Audit-/Logprojektion | `READ_AUDIT` |
| GET | `/api/v1/dashboard/security` | Security-/Integrity-Ereignisse | `READ_AUDIT` |
| GET | `/api/v1/dashboard/compliance/legend` | OWASP-/Framework-Legende und konfigurierte Risikoklasse | `READ_AUDIT` |
| GET | `/api/v1/dashboard/dlq` | Dead-Letter-Queue lesen; Replay separat über CLI | `READ_AUDIT` |
| GET | `/api/v1/dashboard/quality` | Gebundene, nicht bindende Qualitätsserien | `READ_AUDIT` |
| GET | `/api/v1/dashboard/activity` | SCM-Aktivitätsprojektion | `READ_AUDIT` |
| GET | `/api/v1/dashboard/transfer_warnings` | Konfigurierte Providerstandorte und Transferwarnungen | `READ_AUDIT` |
| POST | `/api/v1/dashboard/doctor` | Gemeinsame CLI-Projektprüfung auslösen und bereinigte Einzelbefunde speichern | `RUN_PROVIDER_PROBES` |
| GET | `/api/v1/dashboard/self_check` | Aktive Probe aller wirksamen Taskrouten | `RUN_PROVIDER_PROBES` |
| GET | `/api/v1/dashboard/self-mode/health` | Self-Mode-Betriebsdiagnose | `RUN_OPERATIONS` |
| GET | `/api/v1/health` | Aktiver `HealthCheckCommand`; kein passiver Statusabruf | `RUN_OPERATIONS` |
| POST | `/api/v1/scan` | Issue-Scan anfordern | `RUN_OPERATIONS` |

## Identität und Sitzungen

| Methode | Pfad | Beschreibung | Permission / Zugang |
|---|---|---|---|
| GET | `/api/v1/auth/mode` | Zugriffsmodus und secretfreier Identity-Status | Öffentlich |
| POST | `/api/v1/auth/login` | Lokale Anmeldung; Body `username`, `password` | Öffentlich; nur `local_identity` |
| GET | `/api/v1/auth/check`, `/api/v1/auth/session` | Authentisierung / Actorprojektion | Authentisiert |
| POST | `/api/v1/auth/logout` | Sitzung beenden | Authentisiert; lokale Sessionwrites mit CSRF |
| GET | `/api/v1/admin/users` | Principals und unabhängige Rollen lesen | `MANAGE_IDENTITIES` |
| POST | `/api/v1/admin/users` | Benutzer anlegen (`username`, `password`, `roles`) | `MANAGE_IDENTITIES`; gültige lokale Sitzung |
| POST | `/api/v1/admin/users/{id}` | Rollen, Passwort oder `disabled` ändern | `MANAGE_IDENTITIES`; gültige lokale Sitzung |
| GET | `/api/v1/admin/sessions` | Sessions lesen; optional `?principal_id=…` | `MANAGE_SESSIONS` |
| DELETE | `/api/v1/admin/sessions/{id}` | Einzelne Session widerrufen | `MANAGE_SESSIONS`; gültige lokale Sitzung |
| POST | `/api/v1/admin/sessions/revoke-all` | Alle Sessions widerrufen; `confirmation: REVOKE ALL SESSIONS` erforderlich | `MANAGE_SESSIONS`; gültige lokale Sitzung |
| GET | `/api/v1/admin/tokens` | Tokenmetadaten lesen, ohne Rohwerte | `MANAGE_IDENTITIES` |
| POST | `/api/v1/admin/tokens` | Automation-Token mit `name`, expliziten `permissions` und `lifetime_seconds` erzeugen; Rohwert nur in dieser Antwort | `MANAGE_IDENTITIES`; gültige lokale Sitzung |
| DELETE | `/api/v1/admin/tokens/{id}` | Automation-Token widerrufen | `MANAGE_IDENTITIES`; gültige lokale Sitzung |

## Konfiguration und Einrichtung

| Methode | Pfad | Beschreibung | Permission / Zugang |
|---|---|---|---|
| GET | `/api/v1/setup/status` | Setup-/Configzustand lesen | `READ_CONFIGURATION` |
| POST | `/api/v1/setup/host-transition` | Übergabe zum Speichern oder anschließenden Betriebsstart anfordern | `WRITE_CONFIGURATION`, lokale Admin-Sitzung mit CSRF-Schutz und installierter Hosthelfer |
| POST | `/api/v1/setup/host-claim` | Der Host prüft die einmalige, kurzlebige Bestätigung für genau diese Übergabe im laufenden Dashboard | Nur mit gültiger Anforderungskennung und zugehörigem Einmalnachweis |
| POST | `/api/v1/setup/configure` | Setupwerte validieren und speichern; JSON, höchstens 65.536 Bytes | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/setup/check-repository` | Repository, Labels, Actions-Dateien und Lesbarkeit der Branchregel prüfen | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/setup/propose-ci` | Python-CI auf dem beobachteten Stand zur Vorschau oder nach Bestätigung als PR vorschlagen | `WRITE_CONFIGURATION`; für das Anlegen zusätzlich `RUN_OPERATIONS`; Setupmodus |
| POST | `/api/v1/setup/check-model` | Modellzugang beim gewählten Anbieter prüfen | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/setup/add-provider` | Ersten oder weiteren Anbieterzugang prüfen und speichern. Die Aufgaben behalten ihre Zuordnung. | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/setup/labels` | Konfigurierte Labels im SCM synchronisieren | `RUN_OPERATIONS`; Setupmodus |
| GET | `/api/v1/dashboard/settings` | Gespeicherte und prozesswirksame Settings lesen | `READ_CONFIGURATION` |
| POST | `/api/v1/settings/flag` | Featureflag speichern (`name`, `enabled`) | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/settings/risk-class` | Deployment-Risikoklasse speichern (`risk_class`) | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/settings/attribution` | Attribution speichern (`enabled`, optional `verbosity`); High-Risk-Sperre bleibt bestehen | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/settings/extensions/documentation` | Documentation-Operatorwahl speichern | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/settings/configuration` | Exklusiven LLM-Modus betreten, Entwurf ändern/prüfen/übernehmen oder wiederherstellen | `WRITE_CONFIGURATION`; gültige lokale Sitzung |
| POST | `/api/v1/settings/configuration/probe` | Gespeicherten Taskentwurf prüfen, Status/Zeit/Version binden | `RUN_PROVIDER_PROBES`; Mode-Owner, gültige lokale Sitzung |
| POST | `/api/v1/settings/routing` | Operator: versionierten Routingentwurf im Leerlauf prüfen, ändern, verwerfen oder übernehmen. Keine Endpunkte, Prompts, Wiederherstellung fremder Entwürfe oder neuen Anbieter. | `RUN_OPERATIONS`; lokale Sitzung mit Operatorrolle und CSRF-Schutz |
| POST | `/api/v1/settings/llm/global` | Globale LLM-Konfiguration speichern | `WRITE_CONFIGURATION`; Setupmodus |
| POST | `/api/v1/settings/llm/task` | Taskkonfiguration speichern (`task`, `config`) | `WRITE_CONFIGURATION`; Setupmodus |

## Modelle und Verbrauch

| Methode | Pfad | Beschreibung | Permission / Zugang |
|---|---|---|---|
| GET | `/api/v1/dashboard/llm` | Konfiguration und aktuelle Callprojektion | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/llm/pricing-info` | Metadaten des Preis-/Modellcaches | `READ_DIAGNOSTICS` |
| GET | `/api/v1/dashboard/llm/schedule` | Taskbezogenes Tag-/Nachtrouting lesen | `READ_CONFIGURATION` |
| GET | `/api/v1/dashboard/llm/prompts`, `/api/v1/dashboard/llm/prompts/{name}` | Promptinventur / Inhalt; optional `?scope=…` | `READ_CONFIGURATION` |
| POST | `/api/v1/dashboard/llm/prompts/{name}` | Promptoverride speichern (`content`, optional `scope`) | `WRITE_CONFIGURATION`; Setupmodus |
| DELETE | `/api/v1/dashboard/llm/prompts/{name}` | Override entfernen, idempotent; optional `?scope=…` | `WRITE_CONFIGURATION`; Setupmodus |
| GET | `/api/v1/dashboard/llm/models` | Modellkatalog; `provider` erforderlich, optional `task`, `base_url`, `threshold` (0–100), `margin` (0–1), `cost_advisory` (`true`/`false`) | `RUN_PROVIDER_PROBES`; lokale Provider können Netzwerkzugriff auslösen |
| POST | `/api/v1/dashboard/llm/models/refresh` | Öffentlichen Modellkatalog ohne API-Key aktualisieren | `RUN_OPERATIONS` |
| POST | `/api/v1/dashboard/llm/benchmarks/refresh` | Optionale Benchmarkdaten mit OpenRouter-Key aktualisieren | `RUN_OPERATIONS` |
| POST | `/api/v1/dashboard/llm/test-connection` | Temporäre Providerprobe aus `provider` und `config` | `RUN_PROVIDER_PROBES` |

## Wenn eine Aktion abgewiesen wird

- `Nur als Admin möglich.` und `Watch ist im gestarteten Betriebsdashboard verfügbar.` betreffen unterschiedliche Voraussetzungen. Für Watch als Admin Betriebsmodus und aktive Sitzung kontrollieren. `Startart ungültig.` verlangt für `enabled` einen JSON-Wahrheitswert. Bei „Startart konnte nicht gespeichert werden. Datenverzeichnis prüfen.“ Speicher und Dienstrechte prüfen. Unter **Status → Automatische Verarbeitung** den wirksamen Zustand nachlesen.
- `Operator-Anmeldung erforderlich.` beim Modellrouting verlangt die passende Rolle in einer lokalen Sitzung. Bei `Konfigurationsstatus neu laden.` die Revision neu lesen. `Routing ist nach Abschluss der Einrichtung verfügbar.` verweist auf den Betriebsmodus. Bei HTTP 409 die Rückmeldung zum Entwurf und zur laufenden Arbeit lesen. Erst im Leerlauf bearbeiten und `updated` sowie wirksame Zuordnung kontrollieren.
- `Hostübergabe nicht verfügbar.` oder `Dienstzustand geändert. Einrichtung neu öffnen.` erfordert einen Abgleich von Hosthelfer, Betriebszustand und angeforderter Aktion durch den Admin. Den laufenden Übergang vor einem neuen Versuch prüfen.
- Modellkatalog und Benchmarkdaten sind getrennt. Für Benchmarkdaten den eingerichteten OpenRouter-Zugang prüfen. Bei HTTP 502 die Antwort und den letzten Datenstand lesen. Nach erfolgreicher Abfrage Aktualität und ausgewählte Aufgabe unter **LLM & Kosten** kontrollieren.

[Zuständigkeiten](../operations/dashboard.md#wer-darf-welchen-schritt-ausführen) · [Technische Rückgaben](gruende.md)

## Ergebnis eines Modellkatalog-Aufrufs einordnen

Bei `GET /api/v1/dashboard/llm/models` ist `provider` erforderlich. Ohne weitere Angaben verwendet der Handler `threshold=50`, `margin=0.2` und `cost_advisory=true`. Nichtnumerische Werte, eine Schwelle außerhalb von 0 bis 100, eine Marge außerhalb von 0 bis 1 oder ein anderer Kostenhinweis als `true` oder `false` führen zu HTTP 400. Die Antwort unterstützt den Betreiber bei der Auswahl. Der tatsächlich eingesetzte Anbieter ergibt sich aus dem konkreten [Modellaufruf](../overview/llm-routing.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#http-api-nach-bedienaufgabe) |
