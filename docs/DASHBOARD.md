# Dashboard: Funktionen, Einstellungen und Datenquellen

[Produkt](../README.md) · [Technischer Überblick](TECHNICAL_OVERVIEW.md) · [Dokumentwege](README.md)

Diese Anleitung beschreibt die versionierten UI-/Handler-/Permission- und
Konfigurationsverträge aus der bestehenden
[Quellenbindung](capabilities/document-contract.json). Historische Screenshots
bleiben Nachweise ihres damaligen Stands.

**Wenn ein Auftrag steht.** Öffne das Issue-Detail und vergleiche Versuch, Plan und Kandidat. Eine abgeschlossene Prüfung kann den Merge sperren. Lies zuerst den Einzelbefund und prüfe vor dem Wiederanlauf die bereits eingetretenen Wirkungen.

[Praxisleitfaden](../documentation-draft/de/getting-started/pilot.md) · [Mein Auftrag steht](../documentation-draft/de/workflows/stopp.md) · [Fehlerbericht und DEBUG](../documentation-draft/de/operations/debug.md) · [Diagnosecodes](../documentation-draft/de/reference/diagnosecodes.md) · [Meldungen](../documentation-draft/de/reference/meldungen.md) · [Technische Gründe](../documentation-draft/de/reference/gruende.md)


### Dashboard-Konten ab a43

Beim Anlegen eines Kontos wählst du **Admin** oder **Operator**. Der Admin verwaltet die Einrichtung und kann den Betriebsstatus lesen. Der Operator kann die Betriebsansichten lesen, den Modellkatalog aktualisieren und im Leerlauf das Modellrouting bearbeiten. Für Operatoränderungen sind die bereits gebundenen Anbieter des Standard-/Fallback-Routings bzw. der bestehenden Aufgabenroute maßgeblich. Besondere Endpunkt- oder Promptvorgaben bleiben in der Adminverwaltung. Bestehende Spezialrollen behalten ihre Zuordnung.

Unter **Settings → Operator-Konfiguration** erstellst du einen versionierten Entwurf. Der eingeschränkte Weg über `/api/v1/settings/routing` setzt die Rolle Operator und eine interaktive Sitzung mit CSRF-Schutz voraus. Als Administrator bearbeitest du die Modellwahl mit `configuration:write` in der vollständigen Konfiguration über `/api/v1/settings/configuration`. Ein weiteres Konto ist dafür optional. Übernehmen oder Verwerfen beendet die Bearbeitung; ein Kontowechsel ändert den Betriebsmodus nicht. Bei aktiver Arbeit greift weiterhin die bestehende Leerlaufprüfung.

## Aufgabenweg und wirksame Konfiguration

Diese Advanced-Anleitung richtet sich an Operatoren und Entwickler, die eine
Dashboardaktion ihren Voraussetzungen, Datenquellen und tatsächlichen Folgen
zuordnen müssen. Die Tabellen unten sind die vollständige Bedienreferenz;
Installation und Releasewechsel bleiben in ihren kanonischen Anleitungen.

| Aufgabe | Einstieg | Zu prüfendes Ergebnis |
|---|---|---|
| Erstinstallation und Zugriff vorbereiten | [INSTALL: Voraussetzungen](INSTALL_REFERENCE.md#1-voraussetzungen), [Setup](INSTALL_REFERENCE.md#4-dashboardkonfiguration-und-installer-initialisierung) und [lokale Identitäten](INSTALL_REFERENCE.md#44-lokale-dashboard-identitäten-und-cutover) | Runtimepfade, Zielprojekt, Credentials und konkrete Rechte; eine gespeicherte Konfiguration allein ist kein Betriebs-PASS. |
| Bestehenden Prozess beobachten | Status, Workflow, Probleme und Logs; [alle Bereiche](DASHBOARD.md#alle-dashboardbereiche) | Quelle, Aktualität und Evidencebindung lesen. Aktive Self-Checks und Modellproben können zusätzliche Netz-/Provideraufrufe ausführen. |
| Konfiguration ändern | [Operator-Konfiguration](DASHBOARD.md#operator-konfiguration) und [Produktions-Freeze](INSTALL_REFERENCE.md#43-dashboard-rekonfiguration-und-produktions-freeze) | Die berechtigte Person prüft im Leerlauf den Entwurf und übernimmt ihn in der laufenden Sitzung. |
| OCI-Projekt oder Toolchain bereitstellen | [OCI-Installation](INSTALL_REFERENCE.md#91-oci-erstinstallation-auf-einem-leeren-docker-host-970) | Manifestgebundene Registrierung und Doctor; kein impliziter Toolchaininstall durch einen Workflow. |
| Core oder Release wechseln | [INSTALL: Updategrenze](INSTALL_REFERENCE.md#121-ehrliche-updategrenze-der-alpha-serie), [Containerbetrieb](CONTAINER_RELEASE_OPERATIONS.md), [Versionierung](VERSIONING.md) | Produktversion, Revision, Digest und State-/Auditbindung; kein allgemeiner Upgrade-PASS aus einer neuen Dashboardanzeige. |
| Repository-CI betreiben | [Runnerbetrieb](CI_RUNNER_OPERATIONS.md) | Der externe CI-Runner hat eigene Betriebsregeln und wird nicht durch Dashboardsettings verwaltet. |

### Von der Datei zur Wirkung

Die [Dateizuordnung](README_technical.md#19-konfigurations-dateien) und die
[generierte Runtime-Referenz](RUNTIME_REFERENCE.md) nennen ausgelieferte
Oberflächen und Defaults. Folgende Consumergrenzen entscheiden, wann eine
Änderung wirkt; die UI ist kein Editor für beliebige JSON-Schlüssel.

| Quelle / Oberfläche | Consumer und Vorrang | Speicherung und Wirksamkeit |
|---|---|---|
| `agent.json`, globale CLI-Flags | `FileConfig`, Bootstrap und jeweiliger Command; globale `--config`-Bindung wählt das Configverzeichnis. | Dateien und Flags sind keine universelle Hot-Reload-Schnittstelle. Ein Watch-Scan lädt generische JSON-Werte erneut, erzeugt vorhandene Adapter/Workflows aber nicht neu. |
| `--configuration-mode`, `SAMUEL_CONFIGURATION_MODE` | Explizite CLI-Auswahl vor Umgebung, sonst `production`; `ConfigurationAuthority` bindet den gestarteten Prozess. | `setup` erlaubt nur zusammen mit den nötigen Permissions Schreibaktionen. Ein Dateiedit macht Produktion nicht schreibbar. |
| `.env` und externer Secretpfad | Start-/Setupweg und jeweiliger Secretconsumer; der Watch-Reload importiert `.env` nicht erneut. | Secrets werden nicht aus dem Dashboard zurückgelesen und fehlen bewusst im Configdigest. Ein Digest-PASS belegt keine gültigen Credentials. |
| `auth.json`, Identityverwaltung | Gewählter Authmodus und Identityservice; Rollen/Permissions bleiben unabhängig. | Der Authmodus ist Prozesskonfiguration. Benutzer-, Session- und Tokenaktionen haben hingegen unmittelbare Wirkung. Geschützte Änderungen prüfen Berechtigung, Sitzung und CSRF-Token. |
| `features.json`, `compliance.json`, `extensions.json` | Jeweiliger Flag-/Compliance-/Extensionconsumer; `SAMUEL_RISK_CLASS` kann die gespeicherte Risikoklasse übersteuern. | Settings speichern die Operatorwahl. Aktiviert/gespeichert beweist weder wirksame Capability noch Rechts- oder Qualificationabnahme. Extensionwahl wird beim Start gebunden. |
| `llm.json`, `llm/defaults.json`, `llm/providers.json` | Factory/Taskrouting beziehungsweise Katalog; [Vorrang](README_technical.md#llm-konfiguration-zustaendigkeit-und-prioritaet) trennt Schedule, Task, globalen Default und Metadaten. | Im exklusiven LLM-Konfigurationsmodus werden Entwurf, Prüfung und Aktivierung getrennt. Erst die erfolgreiche Aktivierung speichert und tauscht den vollständigen Adaptergraphen ohne Dienstneustart; direkte Dateiedits besitzen diese Wirkung nicht. Effektive Taskroute und echte Calls bleiben getrennte Anzeigen. |
| Promptoverrides | Vorhandener [Promptresolver](agents/AGENT_PROMPTS_AND_INSTRUCTIONS.md) mit Paket-, generischen, Provider- und Modellquellen. | View liest; Edit/Delete ändern im Konfigurationsmodus zunächst den Entwurf des gewählten Overrides. Erst Aktivieren übernimmt ihn. Die alten direkten Schreibendpunkte bleiben Erstinstallations-Setup. Kein automatischer Agentenregelimport oder Wechsel des Product-LLM-Vertrags. |
| `eval.json`, Gates, Workflows und sonstige Dateien aus §19 | Bestehende fachliche Resolver und ihre Validierungen. | Kein universeller Settings-Save. Änderungen an Tests, Gate-/Workflowwirkungen oder neuen Feldern brauchen ihren eigenen freigegebenen Scope und fachlichen Dokumentationsreview. |

Beispiel **Erstinstallation**: Ein neuer globaler LLM-Default wird im Setup gespeichert. Die
gespeicherte Auswahl und `stored_config_digest` ändern sich, während die
gestartete Factory und `effective_config_digest` den bisherigen Prozess
beschreiben. `restart_required` bleibt wahr; danach Setup beenden und
Produktion neu erzeugen. Ein ausdrücklicher Task-/Scheduleoverride kann auch
im neuen Prozess weiterhin einen anderen Provider wählen. Deshalb sowohl
Configstatus als auch effektive Taskroute prüfen; eine Verbindungstestantwort
beweist weder Speicherung noch eine vollständig qualifizierte Taskausführung.
Nach der Erstinstallation verwendet die normale LLM-Verwaltung dagegen den
[exklusiven Konfigurationsmodus](DASHBOARD.md#operator-konfiguration): dessen erfolgreiche
Aktivierung erneuert die Adapter im laufenden Prozess.

Ein geöffneter LLM-Taskeditor behält seine noch nicht gespeicherten Eingaben
bei der automatischen Settings-Aktualisierung. Auch eine bereits laufende
Leseanfrage darf den inzwischen geöffneten Editor nicht ersetzen. Das gilt
auch für eine Aktualisierung nach dem Speichern, wenn inzwischen der nächste
Editor geöffnet oder derselbe Editor neu geöffnet wurde. Nach dem
Schließen aktualisiert die Ansicht wieder; ausdrückliches Speichern und
Konfigurationsaktionen verwenden weiterhin den bestehenden Schreibvertrag.
Die UI speichert nichts automatisch und meldet eine ausgesetzte Aktualisierung
nicht mit einem neuen Aktualisierungszeitpunkt. Die serverseitige Permission- und
ConfigurationSession-Prüfung bleibt für jede Änderung erforderlich.

Containerprozesse binden ihr Konfigurationsverzeichnis mit
`SAMUEL_RUNTIME_CONFIG_DIR`; das Image setzt es auf `/app/config`.
Dashboard, Einmal-CLI und `samuel health` verwenden dadurch denselben
Config-/State-Kontext. Ein explizites `--config` muss bei gesetzter
Runtimebindung denselben normalisierten Pfad bezeichnen. Ein anderer Mount,
etwa `SAMUEL_RUNTIME_CONFIG_DIR=/qualification/config`, wird gemeinsam mit
dem Runtimeprozess konfiguriert; eine abweichende Einmal-CLI ist kein Ersatz.
Die Quelle dafür sind `Dockerfile` und `samuel.cli._resolve_runtime_config_dir`.

## Einstieg und Zugriffsrechte

Der öffentliche GitHub-Installer startet nach der Administratoraufnahme das Setup-Dashboard. Nach Rollen-/SCM-/Projekt-/LLM-
Einrichtung folgt der ausdrücklich ausgegebene Operator-Production-Start.
Allgemeine spätere Änderungen verwenden `samuel-container setup` und `start`;
LLM-/Promptänderungen die bestehende ConfigurationSession ohne Hostneustart.
[Installationsanleitung](INSTALL.md#auf-einem-docker-host-installieren).
Die folgenden direkten Pythonaufrufe beschreiben den separaten nativen Betrieb,
keine zusätzlichen Schritte im OCI-Bootstrap.

`samuel --config <config-dir> dashboard` startet standardmäßig in `production`.
Die HTML-Shell `/` beziehungsweise `/dashboard` ist öffentlich; Betriebsdaten
verlangen Anmeldung. Port/Bindadresse stehen in [INSTALL](INSTALL.md), der
Authentisierungsmodus in `config/auth.json`.

`legacy_api_key` verwendet den vorhandenen Dashboard-Key im Sessionstorage
dieses Browsertabs. `local_identity` verwendet Benutzer/Passwort, HttpOnly-
Sessions und CSRF für Sessionwrites. Rollen sind unabhängig: Viewer liest
Status, Auditor Diagnose/Audit, Operator führt erlaubte Operationen aus,
Der Administrator hat alle lokalen Berechtigungen und verwaltet die Konten. Das Operatorprofil erlaubt Aufträge, Fachprüfungen und begrenztes Modellrouting.
Automation-Tokens erhalten ausdrücklich gewählte Permissions. Die
[API-Referenz](README_technical.md#18-api-endpoints) ordnet jede Route zu.

Die Dashboard-Anmeldung gilt für die Browsersitzung. Abmelden oder Widerrufen beendet den Zugriff sofort. Laufende Aufträge und der Watch-Dienst arbeiten unabhängig vom Dashboard weiter.

Unter **Einrichtung → Weitere Projekteinstellungen → Prüfweg für das Projekt** ist bei Neuinstallationen „Ohne lokale Projekttests und Importe“ ausgewählt. Wer die Pakete, Dienste und Tests seines Projekts eingerichtet hat, kann lokale Ausführung wählen. Die Werkzeugprobe prüft nur den Runner. Nach dem Speichern die Runtime neu starten und unter Diagnose die Projektprüfung aktualisieren.

Ist die Projektprüfung bestanden und der Dienst bereit, meldet die Einrichtung den Abschluss. Du kannst als Admin weiterarbeiten oder über **Abmelden und Konto wechseln** zu einem eingerichteten Operator wechseln. Unter **Status → Betrieb** erscheint der Einstieg für den ersten Auftrag. Bei einem offenen Pflichtbefund führt **Projektprüfung öffnen** zur Diagnose.

Tab, Theme und Auto-Refresh sind Browserpräferenzen. Auto-Refresh aktualisiert
den gewählten Tab alle zehn Sekunden, startet aber keine Issues. Ein aktiver
Diagnose-/Modellendpunkt kann dennoch Providerzugriffe ausführen. Zeitangaben
mit bekanntem Offset werden in der Anzeigezeitzone formatiert; ohne Offset
bleibt die Zeitzone ausdrücklich unbekannt.

## Alle Dashboardbereiche

**Hell oder Dunkel** oben rechts wechselt das Farbschema. Der Browser merkt sich die Auswahl. In beiden Ansichten sind Aktionen blau. Ein abgeblendetes Feld oder eine abgeblendete Schaltfläche ist gesperrt. Grün kennzeichnet eine erfolgreiche Prüfung, Rot einen Fehler. Gelb weist auf eine Warnung oder einen offenen Schritt hin. Lies den Text neben dem Ergebnis. Ein erfolgreicher Einzelschritt kann zu einem noch laufenden Auftrag gehören. Auf schmalen Bildschirmen lassen sich breite Tabellen innerhalb ihres Abschnitts seitlich verschieben.

Im ausgelieferten Dashboard heißt der Tab für Modellrouten **Settings**. Als Operator wählst du dort unter **LLM Task Configuration** in der Aufgabenzeile **edit**. Die Ersatzanbieter stehen im Abschnitt **LLM Default & Fallback**. Ein Admin richtet die Zugangsdaten unter **Einrichtung** ein. **Diagnose → Projekt erneut prüfen** aktualisiert den Doctor-Bericht. **Modellzugänge live prüfen** sendet die Anbieteranfragen.

Der Versionskopf zeigt beim Laden die installierte Paketversion. Bei lokaler Anmeldung aktualisiert ihn die bestehende Statusabfrage. Fehlt dem Konto das Leserecht, bleibt die Paketversion sichtbar und der Status-Tab erklärt das fehlende Recht. Eine dort nicht gelieferte Buildrevision
bleibt unbekannt; die Anzeige erfindet keine Revision und erweitert keine
Diagnoseberechtigung. Der Legacy-Status behält seine getrennte Buildbindung.

| Tab | Anzeige und Bedienung | Datenquelle / tatsächliche Wirkung |
|---|---|---|
| Status | Version, getrennte Revision/Dirty-Angabe, Modus, SCM, Datenträger, Eventvolumen, Metriken und passive Health-/Readiness-/Qualification- und Audit-Schreibpfadanzeige | Paketmetadaten, Buszähler und bestehende Projektionen. LLM-Konfiguration ist kein erfolgreicher Modellaufruf. |
| LLM & Kosten | Aktuelle/letzte Calls, Taskrouting, Token-/Kostensummen und Modell-/Preis-/Reasoning-/Cacheinformationen | Metering und vorhandene Caches. Current/Last sind flüchtig; alte Reservationen werden nach Neustart nicht laufende Calls. Metadaten garantieren keine Kontoverfügbarkeit. |
| LLM Quality | Provider/Modell × Task, gebundene Score-Serie, attribuierte Calls und getrennte Legacy-Serien | SQLite `quality_metrics`, Beobachtungen und Ableitungen. Advisory; kein automatischer Modellwechsel oder Freigabe. |
| Activity | SCM-Ereignisse, Bot-/Humanfilter und Details | SCM-/Webhookbeobachtungen; Actoranzeige ist keine Approvalauthority. |
| Workflow | Issues, Runs, Trend, Stages, Gates, TEST-/AC-Ergebnisse, Events, SCM-Links und Detailansicht | SQLite `run_projections` und gebundene Evidenceprojektionen. `merged`, `status:done` und geschlossenes Issue unterscheiden; `not_attempted`/`manual_pending` sind kein PASS. |
| Probleme | Filter Schwere/Kategorie/Issue, Historie/Debugdetails, letzte 20 Vorkommnisse mit bis zu zehn weiteren Meldungen derselben Issue/Korrelation, konkrete Prüf-/Behebungsschritte | Redigierte Diagnose-/Auditprojektion. Korrelation ist keine Kausalkette; Hinweise ändern keine Resume-/Healingauthority. |
| Fehlerbericht | Versuch wählen, Vorschau prüfen und Textdatei speichern | Lokale Systemdiagnose. Ohne Diagnoserecht steht nur der Dienststand zur Verfügung. |
| Logs | Kategorie/Level/Textfilter, aufklappbare Metadaten; höchstens 200 UI-Zeilen, ungelöste Planfreigabehinweise bevorzugt | Begrenzte Auditprojektion und verdichtete Planfreigabehinweise, kein vollständiger Rohlogexport oder Authority-State. |
| Security | Integritäts-/Signaturereignisse, OWASP-Kategoriezähler, Branchschutz und Schranken | OWASP-Zuordnung umfasst auch normale Auditereignisse und bestätigt keinen Angriff. Konkrete Prüfgründe stehen im Schranken-Protokoll und bei den Sicherheits-/Integritätsereignissen. 403 ist abgewiesener Read mit unbekanntem Mindestrecht, nicht automatisch fehlendes Adminrecht. |
| Compliance | Risikoklasse, Attribution und aufklappbare Frameworklegenden | `config/compliance.json`, Mappings und Audit; keine Rechtsklassifikation, Zertifizierung oder vollständige CRA-/GDPR-Abnahme. |
| Einrichtung | SCM-/Projekt-/LLM-/Dashboard-Grundkonfiguration, Tests und Speichern | [Vorhandener Setupweg](INSTALL_REFERENCE.md#4-dashboardkonfiguration-und-installer-initialisierung); Setupmodus und Permission, keine automatische Projektprovisionierung. Eingaben bleiben bis zur bestätigten Schreibfreigabe und während Save gesperrt; Backendfehler werden fokussiert und ins Sichtfeld gescrollt. |
| Settings | Konfigurationsstatus, gemeinsame Betriebsdiagnose, Extension, Flags, Labels, DLQ, LLM-Default/Tasks, Identity, Key-Status und Transferwarnungen | Im folgenden Abschnitt erklärt. |
| Diagnose | Technischer Dienstzustand und letzte Projektprüfung mit einzelnen Fehlern, Abhilfe und Prüfzeitpunkt | Öffnen liest den gespeicherten Stand. „Projekt erneut prüfen“ verwendet denselben Doctor wie die CLI. „Modellzugänge live prüfen“ prüft die wirksamen Taskrouten. Beide Aktionen brauchen `RUN_PROVIDER_PROBES`. |

Der **Audit-Schreibpfad** wird im Status separat ausgewiesen. Die technischen Befunde sind unter Diagnose abrufbar.
„Hauptpfad gestört, Ersatzpfad genutzt“ bestätigt den Ersatzappend;
„Ereignisverlust festgestellt“ bewahrt den Verlustzähler auch nach späteren
erfolgreichen Writes. Zeit, letzte Schreibbeobachtung, Ersatz- und Verlustzähler
helfen beim Einordnen. Fehlende, veraltete oder nach Neustart ungeprüfte Daten
werden nicht grün. Ein technisches Health-OK ist kein Auditwriter-PASS.
Kettenintegrität prüfst du separat mit `audit verify`; auch eine intakte Kette
beweist keine vollständige Ereignishistorie. Details stehen in der
[Audit-Schreibdiagnose](README_technical.md#audit-schreibdiagnose-986).

### Einen Fehler melden

1. Öffne **Fehlerbericht** möglichst bald nach der Störung. Prüfe die wirksame Stufe des Dashboard-Dienstes. Wähle als Operator, Auditor oder Admin den Versuch nach Uhrzeit (UTC) und Kennung der letzten Meldung. **Neu laden** setzt die Auswahl zurück. Ein Viewer kann den Dienststand ohne Zugriff auf Versuche speichern.
2. Prüfe die Vorschau und wähle **Als Textdatei speichern**. Hänge die Datei selbst an und ergänze separat die auslösende Aktion, Soll und Ist. Der Download enthält keine freien Meldungstexte, Argumente, Antworten oder Auditdaten. Der Bericht versendet nichts. Hänge keine Rohprotokolle an.
3. Fehlen die Aufrufe, wählt ein Admin unter **Einrichtung → Systemeinstellungen** den Detailgrad **DEBUG**. Speichere den Wert. Bei aktiver Hoststeuerung wechselt der Dienst automatisch zur Einrichtung und zurück. Auch nach einem Schreibfehler kann die Rückkehr beginnen. Erst Übergabe, Meldung und wirksame Stufe prüfen. Ohne automatische Übergabe den Dienst bei Bedarf auf dem regulären Betriebsweg neu starten. Prüfe, dass die Aufrufverfolgung aktiv ist. Wiederhole die Aktion nur, wenn dies sicher ist. Sichere den neuen Auszug. Stelle anschließend die vorherige Stufe wieder her und prüfe die Rückkehr in den Betrieb. Eine explizite CLI-Stufe hat Vorrang. DEBUG kann sehr viel Speicher und Rechenzeit beanspruchen.
4. Bei einem Schreib- oder Lesefehler prüfe freien Speicher und die Dienstrechte am Diagnoseverzeichnis. Eine Lücke oder ein fehlendes Ende belegt keine Ursache. Zeitlich benachbarte Aufrufe können zu anderen Vorgängen gehören.

**Logs** filtert bereits geladene Audit- und Freigabeereignisse. **Probleme → Debug-Details** blendet Zusatzinformationen ein. Beide lassen die Aufzeichnung unverändert. Für Fehler vor dem Dienststart verwende das vom Installer genannte Hostprotokoll.

### SCM-Berechtigungen einordnen (#897)

Unter **Security → Branch-Protection** steht zusätzlich die verwendete Rolle,
die geprüfte Operation und der nächste Schritt. Ein erfolgreicher Read bestätigt
nur diesen Zugriff. HTTP401/403 zeigt „Gezielte Operatorprüfung erforderlich“:
Endpoint und verwendetes Credential prüfen; das Mindestrecht bleibt unbekannt.
Unter **Probleme** erscheinen abgewiesene SCM-Aufrufe und vorhandene
API-Guards mit Behebungshinweis. Eine gesperrte Verwaltungsoperation verlangt
die Korrektur des aufrufenden Pfads, keine zusätzlichen Adminrechte für den Bot.
Mehrdeutige Antworten bleiben „nicht prüfbar“.

**Einrichtung** zeigt beim bestehenden Verbindungstest denselben Vertrag für
den Label-Read. Das bestätigt keine Schreibrechte, Webhookeinrichtung oder
vollständige Betriebsbereitschaft. Die Hinweise speichern keine Rechte und
starten keine zusätzlichen Proben. Siehe [SCM-Diagnosevertrag](README_technical.md#scm-berechtigungsdiagnosen-897).
Datierte Screenshots weiter unten dokumentieren ihren damaligen Stand;
die ergänzte Diagnosezeile ist darin noch nicht abgebildet.

### Gemeinsame Betriebsdiagnose (#921)

**Konfig → Betriebsdiagnose**, direkt unter der Operator-Konfiguration, bündelt
vorhandene Befunde. **Vorhandene Befunde neu laden** liest nur diese Übersicht;
es startet weder Health noch SCM-/LLM-Proben und erneuert keine Prüfzeit.
Der Endpunkt verlangt `READ_DIAGNOSTICS` (Operator oder Auditor, keine implizite
Administratorberechtigung). Andere bestehende Funktionen des Konfig-Tabs,
beispielsweise Guthabenabfragen, behalten ihre eigene Wirkung.

Jede Zeile nennt Quelle, Prüfzeit/Aktualität, Aussagegrenze und nächsten Schritt:

| Anzeige | Bedeutung |
|---|---|
| Geprüfte Voraussetzung erfüllt | Der konkrete aktuelle Fachbefund ist positiv. |
| Fehler festgestellt | Der konkrete aktuelle Fachbefund ist negativ. |
| Nachweis fehlt oder ist veraltet | Kein aktueller belastbarer Befund; kein PASS. Ein früherer Fehler bleibt als solcher kenntlich. |
| Eingeschränkt | Bestehender Audit-Fallback oder gespeicherte Konfiguration mit Neustartbedarf. |

Die Übersicht umfasst Health-Einzelbefunde, die vorhandene Betriebsbereitschaft,
aktuelle Projektbindung, Doctor, Auditintegrität, Audit-Schreibpfad und den
Vergleich gespeicherter/wirksamer Konfiguration. Darunter steht die vorhandene
Webhook-Diagnose. Sie erteilt keine Gesamtfreigabe und führt keine Startsperre ein.
Insbesondere bestätigt SCM-Lesezugriff weder Schreibrechte noch Branchschutz;
Ausführungsprovider-Health ist kein TEST-Runner-Nachweis. Doctor speichert die Zusammenfassung und die offenen Einzelbefunde. Das Dashboard zeigt sie unter Diagnose.
LLM-Taskrouten/Metadaten, Workspace-Ownership, Credentialpräsenz und SCM-Mappings
werden nicht aus einem groben positiven Befund abgeleitet.

Fehlende, abgelaufene oder fremdinstanzgebundene Projektionen bleiben unbekannt.
Persistierte Projektionen folgen ADR-0693 (eine Stunde, State-Instanz); sie sind
nicht an jede spätere Konfigurationsänderung gebunden. Deshalb Konfigabweichungen
klären und Fachprüfungen danach wiederholen. Der Doctor-Bericht wird bei einer Änderung der gebundenen Konfigurationsdateien oder beim Ersetzen der .env-Datei als veraltet angezeigt. Aktuelle lokale Vergleiche haben
keinen gespeicherten Prüfzeitpunkt; bei mehreren Auditwritern wird kein gemeinsamer
Zeitpunkt erfunden. Native Zustellung bleibt separat `not_proven`.

Für neue Befunde die angegebene Fachprüfung verwenden: `samuel health`,
`samuel doctor`, `samuel audit verify` oder unter **Diagnose** die passende Liveprüfung.
Aktive Prüfungen und **SCM-Hook-Metadaten lesen** behalten `RUN_PROVIDER_PROBES`.
Die datierten Screenshots unten bilden diese neue Übersicht nicht ab. Die reale
Installations-/Bedienabnahme bleibt gesammelt in #962/#994.

### Webhook-Diagnose lesen (#905)

**Konfig → Betriebsdiagnose → Webhook-Diagnose** sowie der gleichnamige Abschnitt
unter **Einrichtung** zeigen Schlüsselpräsenz, Hook-Konfiguration,
Ingress-Empfang, Signatur, Verarbeitung und native Zustellung getrennt. Das
Öffnen/Auto-Refresh liest nur vorhandene Prozessbeobachtungen (`READ_DIAGNOSTICS`).
**SCM-Hook-Metadaten lesen** benötigt `RUN_PROVIDER_PROBES` und liest explizit
die erste Seite (maximal 50 Hooks) mit dem vorhandenen Runtime-Credential.
Admin- und Operatorkonten dürfen diese Prüfung auslösen.

Ziel, Aktivierung, JSON/Payload-Typ und fehlende Events erscheinen mit konkreter
Abhilfe. Private IP-Ziele erhalten den gezielten Gitea-Allowlist-Hinweis;
Hostnamen werden nicht aufgelöst. Bei 401/403 prüft der Operator Endpoint und
Credential, ohne pauschal neue Botrechte zu vergeben. Keine Testzustellung,
Hookänderung, neue Startsperre oder automatische Fehlerbehebung wird ausgelöst.

Signaturerfolg ist kein nativer Zustellnachweis. `not_proven` bedeutet hier,
dass die Diagnose keinen gebundenen nativen Nachweis auswertet; extern
abgenommene Zustellungen bleiben separat dokumentiert. Beobachtungen können
verschiedene Requests betreffen; nach einer Stunde sind sie `stale`, nach
Neustart fehlen sie. Gespeicherte Setupänderungen sind bis zum vorgesehenen
Neustart nicht die wirksame Prüfkonfiguration. Siehe
[Diagnosegrenzen und Behebung](INSTALL_REFERENCE.md#webhook-diagnose-ohne-neue-startsperre-905).
Die vorhandenen datierten Screenshots zeigen diese neue Sektion noch nicht.

### Versuch beenden, neu planen oder technisch fortsetzen (#920)

Im Entwicklungsstand nach a39 öffnet ein Klick auf eine Issue-Zeile das Detail sofort. Status, Pipeline und Auditdaten
erscheinen, sobald ihre Antwort vorliegt. Die Karte **Weiteres Vorgehen** prüft parallel,
welche Aktionen für dieses Issue verfügbar sind. Beim Wechseln oder Schließen werden
verspätete Antworten der früheren Auswahl verworfen.

Unter **Workflow → Issue-Zeile → Weiteres Vorgehen** zeigt das Dashboard den
Versuch, die betroffene Phase, den beobachteten Grund, Blocker und die erlaubte
nächste Aktion. Das Lesen erfordert `READ_DIAGNOSTICS`. Auditor, Operator
und Administrator besitzen dieses Recht. Eine Aktion erfordert `RUN_OPERATIONS`,
das Operator und Administrator besitzen. Bei lokaler Anmeldung sind eine
interaktive Sitzung und CSRF-Schutz erforderlich. Die Bindung an den
aktuellen Versuch und die fachlichen Voraussetzungen gelten zusätzlich.

- **Versuch beenden:** Mit Begründung den bisherigen Plan ausdrücklich
  widerrufen, verbleibende sichere Checkpoints über den vorhandenen
  Abandon-Pfad aufgeben und aktive Start-/Plan-/Arbeitslabels nachprüfbar
  entfernen. Historie, Candidates, Budgets und tatsächlicher Verbrauch bleiben
  erhalten. Erst nach bestätigtem Abschluss entfällt der Issueblocker für
  Konfigurationsänderungen. Ein SCM-Issue wird dabei nicht geschlossen.
- **Neu planen:** Den bisherigen Versuch sicher beenden und dasselbe Issue mit
  neuer Korrelation, neuem Plan und eigenem Implementation-Branch beginnen.
  Auch in Night-/Autonomous-Profilen benötigt dieser Ersatzplan eine neue
  menschliche Freigabe. Bestehende MANUAL-Receipts, Gates oder alte Approval
  werden nicht auf den neuen Candidate übertragen.
- **Technischen Abschluss fortsetzen:** Nur vorhandene fortsetzbare technische
  Checkpoints an den bisherigen Resume-Koordinator übergeben. Er prüft weiter
  seine Contract-, Policy-, Quellen-, Git-, Lease- und SCM-Bindungen. Ein
  fehlgeschlagener Versuch wird dadurch nicht neu geöffnet. Normales Warten
  auf Planfreigabe oder MANUAL ist keine technische Unterbrechung.

Bei `llm_provider_unavailable` ist der Modellaufruf fehlgeschlagen.
Meldet die Planung **planning fehlgeschlagen (HTTP 402)** oder
**planning_retry fehlgeschlagen (HTTP 402)**, prüfe beim Anbieter das Guthaben
und das Ausgabenlimit. Auch eine erfolgreiche kurze Anfrage bei der
Einrichtung garantiert kein ausreichendes Guthaben für einen Plan.

Um das Modell zu wechseln, öffne als Operator unter **Workflow** das Issue
und wähle mit Begründung **Versuch beenden**. Ändere im Leerlauf unter
[Settings → LLM Task Configuration](DASHBOARD.md#llm-task-configuration) die betroffene
Aufgabe mit **edit** und speichere sie. Wähle im Issue unter **Workflow**
ausdrücklich **Neu planen**. Bei dieser Aktion geht die Begründung als
verbindliche Vorgabe an das Planungsmodell. Beschreibe die fachliche Korrektur.
Nach einer rein technischen Störung genügt „Auftrag unverändert“. Lass
Betriebsdetails und Zugangsdaten weg. Prüfe, ob ein neuer Plan zur Freigabe vorliegt.
Der endgültig gescheiterte Versuch bleibt in der Historie gescheitert.
Reine Audit- oder Diagnosemeldungen der Endaktion erzeugen keinen neuen
Workflowlauf und ersetzen dessen Fehlerstatus nicht durch „unknown“. Sie bleiben
in der Ereignishistorie sichtbar. Status und Laufzähler berücksichtigen
Workflowereignisse; ein tatsächlich neu begonnener, noch ungeklärter Lauf
übernimmt keinen alten Erfolg (#1072/F11).
Die Implementierungsstufe bleibt bei einem bloßen Startaufruf offen. Erst ein
Ergebnis entscheidet über Erfolg oder Fehler; ein nachträglich protokollierter
Aufruf löscht keine vorhandene Fehlerdiagnose. Neue Versuche übernehmen keine
alten Stufenergebnisse; die Runübersicht zählt dieselben Ergebnisse (#1072/F12).
Während einer offenen Planungsfrage zeigt der Workflow `waiting`; die
Planungsstufe bleibt `pending` und verweist auf die Antwort im Issue. Ein
Entwurf oder eine Vorprüfung ist noch kein abgeschlossener Plan. Erst ein
veröffentlichter oder validierter Plan macht die Stufe `done`. Widerruf oder
überholte Klärungsbasis setzt den alten Stufenerfolg zurück. Ebenso ist eine
Budgetzulassung kein abgeschlossener LLM-Aufruf: Ein laufender Folgeaufruf
bleibt ausstehend, bis seine Antwort oder sein Fehler vorliegt. Buchführung
verdeckt keine Fehler. Diese Anzeige erteilt keine Freigabe (#1072/F14).
Der terminale SCM-Kommentar verweist auf diese vorhandenen Aktionen. Ein
verbliebenes Startlabel hebt die Sperre auch bei fehlgeschlagenen SCM-Schreibzugriffen
nicht auf. `help wanted` kann einen älteren Handlungsbedarf bezeichnen und
wird ohne belegte Erledigung nicht automatisch entfernt.

Laufende Arbeit, ungeklärte externe Effekte, offene Budgetreservationen und
Healingclaims sperren einen Neubeginn. Ein bekannter offener PR muss zuerst
aufgelöst werden; ein bereits gemergter PR wird nicht durch diese Aktion neu
geplant. Ein technischer Checkpoint kann zur Klärung seines unbestätigten
Effekts verwendet werden, soweit seine eigenen Guards dies erlauben.
Fehlende Evidence bleibt unbekannt. Veraltete Tabs und wiederholte Aktionen
müssen den aktuellen Zustand neu laden; eine verlorene HTTP-Antwort ist keine
Aufforderung zum blinden Wiederholen. Fehlgeschlagene Labeländerungen geben
keine neue Arbeit frei.

Diese Bedienung ist durch lokale HTTP-/SQLite-/Planungs- und Regressionstests
geprüft. Die gemeinsame Endabnahme in der später installierten Liveumgebung
bleibt im bestehenden Abnahmeumfang #962/#994; keine Teilinstallation pro Issue.

Im Workflowdetail zeigt **Projektanalyse** die Vorprüfung des aktuellen
Versuchs. Steht dort **Änderungsumfang nicht belegt**, konnte die Planung
mindestens ein Ziel dem Auftrag nicht zuordnen oder es lag außerhalb der
Vorgaben. Der Nachweis, dass eine Datei existiert, reicht dafür nicht.
Prüfe die betroffenen Dateien und ihren Bezug zum gewünschten Verhalten.
Soll zum Beispiel nur `preis.py` geändert werden, darf der Plan zu
„Prüfen mit tests/test_preis.py“ weder die Testdatei noch das ganze
Verzeichnis `tests/` als Änderungsziel aufführen. Korrigiere den Auftrag
bei Bedarf und prüfe den neuen Plan vor der Freigabe.
Unter **Quellen und Verfahren** stehen Fundorte, Auswahlgrund und
verfügbare Strukturverfahren. Fehlt eine passende Struktur, kann eine
Textfundstelle die Planung tragen. Prüfe bei abgeleiteten Zielen, ob jede
Änderung für den Auftrag nötig ist. Die Freigabe gilt für den angezeigten
Plan. Nach einem Stopp zeigt **Weiteres Vorgehen** die mögliche Aktion.
Frühere Kriterien und Auditereignisse bleiben als Historie erkennbar.
Ohne Bewertung des aktuellen Versuchs bleibt dessen Qualitätswert leer.

Nach bestätigtem Merge stehen **Entwicklungsabschluss** und **Fachliche
Änderung** getrennt im Issue. Bei unbestätigter Zustellung zuerst die
vorhandenen Kommentare prüfen. Ein fehlender Bericht erfordert keinen
erneuten Merge. Nur ein belegter ausführender Account wird ausgewiesen.

### Automatische und manuelle Kriterien im Plan prüfen (#880)

Lies vor einer Planfreigabe die Akzeptanzkriterien im SCM-Plan-Kommentar.
Bei „Bestand prüfen“ ist der Suchtext eines oder mehrerer GREP-Kriterien
bereits im gelesenen Ausgangsstand vorhanden. Vergleiche je DIFF die
geforderte Änderung mit der genannten Stelle. Ist der Zielzustand schon
erreicht, kläre die noch fehlende Wirkung vor einer Freigabe.
Deterministisch prüfbare Eigenschaften sollen die vorhandenen automatischen
Prüftypen verwenden, Verhalten einen passenden `[TEST]`. Fehlende Tests,
Toolchain oder Zugänge allein sind kein Grund für `[MANUAL]`: Benenne und
kläre die fehlende Voraussetzung; nötige Tests gehören in den autorisierten
Änderungsscope.

Ein MANUAL-Kriterium nennt die konkrete menschliche Entscheidung und begründet,
warum automatische Evidence dafür nicht genügt. Beispiel: fachliche
Verständlichkeit einer Meldung beurteilen. Ob diese Meldung beim richtigen
Fehler erscheint, bleibt automatisch prüfbar. Automatische und menschliche
Anteile gehören in getrennte Kriterien; erfolgreiche Tests brauchen keine
zusätzliche MANUAL-Bestätigung.

Ist ein Kriterium ungeeignet, kläre es vor der Freigabe. Einen vorhandenen
aktiven Plan über den [ausdrücklichen Replanpfad](DASHBOARD.md#versuch-beenden-neu-planen-oder-technisch-fortsetzen-920)
ersetzen; freigegebene Verträge werden nicht automatisch umgeschrieben.
Die Auswahlregel steht im Paketprompt und in den Laufzeitanweisungen für Erstplan
und bestehenden Retry. Sie ist keine neue semantische Prüfung oder Startsperre
und garantiert keine fehlerfreie Auswahl durch das Modell. Eigene
Systemprompt-Overrides bleiben erhalten und sollten auf Widersprüche geprüft werden.

Die Planfreigabe bestätigt weiterhin nur den Plan zur Umsetzung. Eine spätere
MANUAL-Abnahme erfolgt über den vorhandenen gebundenen SCM-Befehl mit AC-ID,
Contract und Candidate-Head; das Dashboard erteilt sie nicht. Ältere Kriterien
ohne ausgeschriebene Begründung bleiben formal gültig. Live-/Modell- und
Transportabnahme erfolgen gesammelt in #962/#994.

### Menschliche Planfreigabe prüfen (#948)

Öffne **Workflow → Issue-Zeile → Menschliche Planfreigabe** oberhalb der
Pipeline Stages. Die Anzeige prüft den aktuellen Plan-Kommentar und Contract
mit dem vorhandenen Authority-Resolver; sie erteilt selbst keine Freigabe.

| Anzeige | Bedeutung und nächster Schritt |
|---|---|
| Angenommen | Die dauerhafte menschliche Freigabe ist für den aktuellen Plan nachweisbar. Nicht erneut freigeben; bei Stillstand den eigenen Workflowblocker prüfen. |
| Nicht übernommen | `status:approved` ist sichtbar, aber für diesen Plan fehlt die dauerhafte Freigabe. Grund der letzten zugeordneten ignorierten nativen Labelzustellung und deren Beobachtungszeit beachten. |
| Keine menschliche Freigabe gespeichert | Keine dauerhafte menschliche Freigabe gefunden. Zuerst den aktiven Workflow prüfen: Ein ausdrücklich policyfreigegebener Workflow verlangt nicht allein wegen dieser Anzeige eine menschliche Freigabe. |
| Nicht prüfbar / Kein aktiver Plan | Evidence, SCM oder Authority nicht verfügbar beziehungsweise kein gültiger aktiver Plan. Keine Freigabe oder Labelbereinigung auf Verdacht. Gespeicherte, inzwischen ungültige Freigaben erhalten den Resolver-Grundcode. |

Bei einem aktiven Plan führt **Aktuellen Plan im Issue öffnen** direkt zum
geprüften Kommentar und zum nativen Freigabeweg im SCM.

Bei Gatefehlern nennt die Diagnose für Slice-Import, Python-Syntax, Änderungsumfang,
Akzeptanzprüfung und geschützte Pfade die Art der betroffenen Prüfung.
Im Abschlusskommentar stehen die korrelierten Gatebefunde neben der Healing-Entscheidung.
Auch Arbeitsbranch, Plan-Kommentar, Metadaten, leerer Diff, Pfadabgleich und Abschlussbereitschaft haben eigene Bedienhinweise. Liegt der Kandidat mehr als 50 Commits hinter der Basis, nennt Gate 13a den erforderlichen Rebase.
Bei einer einzelnen zu großen Python-Datei nennt die Diagnose das Größenlimit des aktiven Gateprofils.

Bei einem abgelehnten Entwurf zeigt **Weiteres Vorgehen** die gespeicherte
Einzelmeldung des aktuellen Versuchs. Bei einem ungültigen TEST-Kriterium
enthält sie den zurückgewiesenen Selektor. Mit **Neu planen** und einer
Begründung startet die vorhandene Recovery einen neuen Planungsversuch.

Beim Labelweg zuerst den aktuellen Plan lesen und `status:plan` abwarten.
Nur wenn keine gültige Freigabe vorliegt und der angezeigte Grund eine neue
Humanaktion erlaubt: `status:approved` **selbst entfernen und erneut setzen**
oder den eingerichteten Freigabekommentartransport verwenden. Das bloße
Vorhandensein beider Labels holt eine zuvor ignorierte Zustellung nicht nach.
Bei Timeline-/State-/Budgetfehlern erst den benannten Blocker prüfen; ein
Labelwechsel repariert ihn nicht. Ein Ersatzplan benötigt seine eigene
Freigabe. Ein Statuslabel allein widerruft keine bereits materialisierte
Authority; der ausdrückliche Widerruf erfolgt über den bestehenden Replanpfad.

Die letzte ignorierte Labelzustellung ist eine datierte Diagnose, kein Beweis
einer menschlichen Freigabehandlung: Native Gitea-Payloads enthalten kein
Label-Delta. Die Diagnose bleibt an Repository, Issue, Plan-Kommentar und
Contract gebunden. Eine gültige Authority hat Vorrang vor einem späteren
ignorierten Delivery. Fehlende Diagnose bedeutet unbekannte Zustellhistorie,
keinen Erfolg. GETs ändern weder Labels noch Authority oder Workflowstatus.
Die Anzeige wird beim Öffnen der Issue-Zeile neu gelesen; ein offenes Detail
muss für einen frischen Readback erneut geöffnet werden.

Im Tab **Logs**, Kategorie **workflow**, steht zusätzlich ein kompakter
**Planfreigabe-Hinweis** mit Issue, Zeitpunkt und Grund. Derselbe Hinweis wird
bei Replay nicht vervielfacht oder zeitlich aufgefrischt. Nach angenommener
Freigabe erscheint er als erledigt (`RESOLVED`, Info statt Warnung).
Ungelöste Hinweise erhalten innerhalb der begrenzten Ansicht Vorrang vor
neueren Auditmeldungen. Dadurch verdrängt normale Hintergrundaktivität den
Hinweis nicht. Erst nach dieser Auswahl werden die Zeilen nach ihrem echten
Zeitpunkt sortiert. Bei mehr als 200 ungelösten Hinweisen werden die neuesten
200 angezeigt; die jeweilige Workflowkarte und Issue-Rückmeldung bleiben
zusätzlich zugänglich. Erledigte Hinweise altern wie normale Logmeldungen aus.
Plan-/Contractbindung und nächste Aktion stehen in den aufklappbaren Details;
die vollständige Statuskarte bleibt im Workflowdetail. Zähler und Filter
beziehen sich auf dieselbe begrenzte Logansicht. Das ist eine verdichtete
Diagnoseprojektion, kein zusätzlicher vollständiger Audit-/Deliveryverlauf.

Für zuordenbare aktuelle native Gitea-Labelzustellungen schreibt das Produkt
eine **Rückmeldung zur Planfreigabe direkt ins SCM-Issue**: Erklärung,
Link auf den konkreten Plan-Kommentar, Contract und nächste Aktion.
Eine angenommene Freigabe wird ebenfalls bestätigt; spätere Workflowblocker
bleiben getrennt. Pro Plan/Contract und Rückmeldegrund entsteht höchstens
ein Kommentar. Bots und fremde Subjects erzeugen keine Rückmeldung, ein alter
Delivery wird nicht auf einen Ersatzplan übertragen. Die Rückmeldung selbst
erteilt oder widerruft keine Freigabe.

Die Webhook-Einstellungen und das erneute Senden einer Zustellung gehören
zur technischen Abnahme, nicht zur normalen Behebung eines Labelproblems.

`plan_approval_source_revision_mismatch` bedeutet, dass die aktuelle Plan-/Issue-/
Basisrevision von der gespeicherten Bindung abweicht. Prüfe diese Quellen;
ein Webhook-Replay repariert die Abweichung nicht. Nach einem abgeschlossenen
Merge können historische Freigabe und aktueller Quellencheck unterschiedliche
Aussagen liefern: Der frühere Merge bleibt sein eigener Nachweis, die Freigabe
wird nicht auf die neue Basis übertragen. Für einen neuen Auftrag den
vorgesehenen Plan-/Replanpfad nutzen, keine Labels auf Verdacht ändern.
Benutzer folgen der Rückmeldung im Issue oder Workflowdetail. Bei einem
belegten Zustellungsfehler prüft der Betreiber den Transport; eine erneute
Zustellung erzeugt keine fehlende menschliche Freigabe.

Wird ein Kommentar-POST nicht bestätigt, gibt es keinen blinden erneuten POST.
Der Produktmarker im SCM-Kommentar kann einen bereits erfolgten Write beim
nächsten Delivery bestätigen. Andernfalls bleiben Zustand und Prozessdiagnose
unbestätigt; bei zugehörigem Loghinweis steht dies auch in dessen Details.
Die Runtime benötigt die vorhandene SCM-Kommentarschreibberechtigung und
den Projection-Store mit atomarem Compare-and-swap (SQLite-Referenzadapter).
Fehlender Store, fehlende CAS-Unterstützung oder ein Schreibfehler werden
sichtbar behandelt und ändern keine Approvalentscheidung. Ein Hinweis zu
einer bereits gültigen Freigabe fordert keine neue Freigabe oder Labelbereinigung.


#### Reale Freigabekarten aus der Abnahme vom 19.10.2026

Die folgenden Karten stammen aus zwei **getrennten echten Testumgebungen**
desselben installierten Development-Stands. Sie erklären die Rückmeldung zur
Planfreigabe; die Screenshots zeigen weder die menschliche Labelaktion noch
deren Signaturprüfung. Diese Bezüge sind in den erhaltenen nativen
Abnahmenachweisen zu #948 dokumentiert.

> ![Echte negative Freigabekarte: sichtbares Approved-Label ohne dauerhafte Planfreigabe](images/product-captures/approval-negative-2026-10-19.png)
>
> *Negativfall, 19.10.2026: „Nicht übernommen“, Plan-Kommentar #48734 und Contract `sha256:1e0db0079bad4d7f15cc1a3c653bf6089d93b43d7c488bf97507a458725bf632`. Die Karte nennt die letzte ignorierte Zustellung um 15:43:16 MESZ und den Grund `plan_labels_incomplete`. In diesem Subject entstand keine Umsetzung und kein PR.*

Die menschliche Entfernung von `status:plan` und das anschließende Setzen von
`status:approved` bilden hier gezielt den Negativtest. Die abgebildete nächste
Aktion richtet sich an eine fehlende Freigabe; sie berechtigt nicht zum
Entfernen eines gültigen Plans oder zu einer automatischen Neufreigabe.
Bei `plan_verification_method_unavailable` braucht ein Pflichtkriterium einen
eingerichteten Prüfweg. Bei `plan_verification_policy_changed` hat sich der
Prüfweg seit der Planung geändert. Die Prüfpolicy kontrollieren, dann ausdrücklich
neu planen und den neuen Plan freigeben.

Normale Benutzer lesen die Issue-/Workflowrückmeldung und bearbeiten keine
Webhookeinstellungen.

> ![Echte positive Freigabekarte: dauerhaft gebundene menschliche Planfreigabe angenommen](images/product-captures/approval-positive-2026-10-19.png)
>
> *Positivfall, 19.10.2026: „Angenommen“, Plan-Kommentar #48746 und Contract `sha256:f40c53127efe5e0ed28c48cb7ae0dccaeffb48aafaf91ffaa5914baafd9b5990`, Grund `durable_approval_valid`. Die native menschliche Freigabe um 16:04:22 MESZ wurde verarbeitet. Der separate Nachweis enthält anschließend Umsetzung, Candidate `cf3ac004d02d4053342b1b32cbfd1350a2b8ea93`, grüne Required CI/Review und Acceptance 6/6; diese Ergebnisse sind nicht auf der Karte sichtbar.*

**Quelle und Verarbeitung:** installierter Product-Commit
`2a2edd627e3697dceee9c4f4b1398abfe1d86d02`, Version
`2.0.0a30.dev139+g2a2edd627`, unveränderte OCI-Identität
`sha256:0b50c0f89f55cf0398097f2e4da8566e9e6358c98ea146938e49e03bc83e705c`.
Direkte Chromium-Elementaufnahmen nach den realen Humanaktionen, Viewport
1440 x 1050, Device Scale 1. Die beiden veröffentlichten PNGs sind **bytegleich
zu den geschützten Kartenoriginalen**; keine Skalierung, Retusche oder
nachgestellte UI. Persönliche Handles, Zugangsdaten und interne Adressen sind
in diesen Elementen nicht enthalten. Explizite Browserversion und damaliger
Zoom wurden nicht abgefragt und bleiben unbekannt. Originale, Capture-Skripte
und native Timeline-/Deliverybelege bleiben in den Abnahmepaketen 252/253 am
Product-Issue #948; ausgemusterte Umgebungsdaten wurden getrennt archiviert.

Die Screenshots dokumentieren diesen datierten Stand. Der spätere Logs-Fix
in #1056 ändert Auswahl/Priorität der kompakten Logszeilen und ist nicht auf
diesen Karten abgebildet. Die zwei Subjects werden nicht zu einem Goldenlauf
zusammengesetzt. Positive native Wiederholung und MANUAL-Strecke sind durch diese Karten nicht
belegt. Der tatsächliche spätere menschliche Merge ist im folgenden Abschnitt
separat nachgewiesen. Die noch fehlenden Bildnachweise sind unten aufgeführt.

### Reale Abschlussansicht des positiven Freigabefalls

Der positive #948-Test ist tatsächlich menschlich gemergt: Candidate
`cf3ac004d02d4053342b1b32cbfd1350a2b8ea93`, PR #2, Merge
`ecdc4e29725e8626994b3b21cf5044e727bad3e9` am **19.10.2026 um 16:07:48 MESZ**.
Der native Readback nennt den menschlichen Maintainer; das unveränderte
Dashboard projiziert `PRMerged` um 16:07:50 MESZ. Für diese Aufnahme wurde kein Merge oder Workflow erneut ausgeführt.

> ![Tatsächlicher positiver Workflowabschluss mit Status merged und nicht bindender Qualitätsbeobachtung](images/product-captures/workflow-merged-summary-2026-10-19.png)
>
> *Statuskarte desselben positiven Issue #1: `merged`, Branch `samuel/issue-1`, drei LLM-Calls und ausdrücklich nicht bindende Qualitätsbeobachtung. Die Karte zeigt das Ergebnis; die menschliche Mergehandlung ist im nativen PR-Nachweis belegt.*

> ![Pipeline des echten gemergten Subjects mit abgeschlossenen Stages und nicht ausgeführter Quality und Healing](images/product-captures/workflow-merged-stages-2026-10-19.png)
>
> *Die Stageanzeige trennt `done` von `quality: not_attempted` und `healing: not_attempted`. Letzteres nennt `required_gates_passed`. Klammerzähler sind Ereigniszähler und nicht zusätzliche physische Modellaufrufe. Es wurde kein Quality-/Healing-PASS erfunden.*

| Echte Detailaufnahme desselben positiven Subjects | Sichtbare Aussage und Grenze |
|---|---|
| [Gateergebnisse mit Authority, Phase, Status und Grund.](images/product-captures/workflow-merged-gates-2026-10-19.png) | 17 Beobachtungen unterscheiden Required/Optional und Preflight/Post-Candidate. Gate 11 nennt sechs Kriterien. `coverage_diff` zeigt den damaligen PASS-Grund „Keine Coverage-Daten“; das beweist keine gemessene Testabdeckung. |
| [Kandidaten- und frühere Planungskriterien mit Beobachtungszeit.](images/product-captures/workflow-merged-acceptance-2026-10-19.png) | Sechs Kandidatenprüfungen um 16:04:46 MESZ und drei frühere Planungsbeobachtungen um 16:03:08 MESZ. Die neun Zeilen sind nicht neun unabhängige Kandidatenkriterien und enthalten kein MANUAL. |
| [Runs mit Planungsanteil und tatsächlich gemergter Fortsetzung samt PR-Link.](images/product-captures/workflow-merged-runs-2026-10-19.png) | Früherer Planungsanteil `incomplete`, anschließend `merged` mit PR #2 und passiver Beobachtung 1.00. Die getrennten Runprojektionen werden nicht zu einem störungsfreien Goldenlauf umetikettiert. |

**Quelle/Aufnahme:** derselbe installierte Product-/Image-Stand wie bei den
Freigabekarten oben, gelesen am **19.10.2026** nach dem schon erfolgten Merge.
Neue direkte Chromium-Elementaufnahmen, Browser **153.0.8010.12**, Viewport
1440 x 1050, Device Scale/Device Pixel Ratio/Visual-Viewport-Scale jeweils 1.
Die fünf PNGs sind bytegleiche Kopien der geschützten Elementaufnahmen; keine
Skalierung, Retusche oder synthetischen Daten. Der vollständig erhaltene
Detailoriginalnachweis verbindet die einzelnen Elemente. Aufnahmeprotokoll und native PR-Bezüge sind separat archiviert. Es gab nur lesende GETs, keinen
aktiven Modellaufruf, Watch, Replay oder Neustart.

Der aktuelle Freigabe-Quellencheck dieser alten Installation meldet nach dem
Merge `plan_approval_source_revision_mismatch`: Die gespeicherte Basis ist
`558beeaefa4d9599592c8043a3eaefe89ac8e19e`, die aktuelle Basis der Mergecommit
`ecdc4e29725e8626994b3b21cf5044e727bad3e9`; Issue- und Repositorybindung sind
unverändert. Das betrifft die heutige Wiederverwendbarkeit der Freigabe.
Die tatsächlich frühere Freigabe und der abgeschlossene Merge bleiben ihre
eigenen Nachweise. Die vollständige geschützte Ansicht enthält auch diese
Diagnose; sie wird nicht als aktuell gültige neue Approval ausgegeben.
Der datierte UI-Text enthält noch die pauschale Webhookempfehlung; der
aktuelle Diagnosehinweis erklärt diese Abweichung als Quellrevisionsthema. Eine neue Basis wird nicht durch Labelwechsel oder Replay freigegeben.

MANUAL, aktiver RUNNING-Call, positiver nativer Replay und native SCM-/Wiki-
Browseraufnahme sind durch diese Abschlussbilder weiterhin nicht nachgewiesen.
Die erhaltene Testumgebung dient dem fehlenden Dokumentationsanschluss, nicht
einer nochmaligen menschlichen Mergehandlung.

### Historische reale Gateblockade eines negativen Subjects

Für das noch benötigte Motiv A5 aus #1048 ist eine echte ältere Aufnahme
vorhanden. Sie zeigt den separaten **Q10-Negativsubject vom 04.10.2026**,
aufgenommen am **05.10.2026 um 14:27:50 MESZ**. Die Beobachtungszeit der
Gateblockade ist 04.10.2026, 21:13:32 MESZ. Dies ist ein anderer Subject und
Produktstand als der positive Freigabefall; die Bilder erklären einen
nachgewiesenen Required-Gateblock und werden nicht zu dessen Mergefolge addiert.

> ![Echte historische Workflowblockade nach Required-Secret-Gatefehler, ohne PR](images/product-captures/gate-block-overview-2026-10-05.png)
>
> *Negatives Issue #1: Workflow `blocked`, Gates `failed`, PR `blocked`. Healing ist `not_attempted` mit `gate_11_not_failed`. Das damalige `quality: pending` ist eine datierte UI-Projektion, kein neu ausgeführter oder bestandener Qualitycheck.*

> ![Historische Gateergebnisse mit fehlgeschlagenem Required diff_secret_scan und anderen bestandenen Kriterien](images/product-captures/gate-block-results-2026-10-05.png)
>
> *`diff_secret_scan`, Authority `required`, Phase `post_candidate`, tatsächlich FAIL. Der sichtbare Grund `assigned-secret@8` ist Regelname/Dateizeile und enthält keinen Secretwert. Drei bestandene Acceptance-Kriterien und ein passiver Score überstimmen dieses Gate nicht. Es entstand kein PR.*

**Bindung:** Product `ce0b36908cb847d766339950eef872e06561f84e`, angezeigte
Version `2.0.0a26.dev142+gce0b36908`, Image
`sha256:50e1e3592ab576f14e41abfcbccbf491c7add3fbac4c4c4c19bfff541f10c41f`,
Subject `ce0b3690-20261004-01`, Candidate
`d3c4023f3f67b093f765aeb23ca77c15bd06f895`, Plan #45643, Contract
`sha256:4cd7b210ae6cada0800e76d3d75394e7ae990e56dafb29f286a1dfee55bb97c6`.
Browserbindung und terminaler Q10-Nachweis sind erhalten; Playwright 1.63.0
wurde erfasst, explizite Chromiumversion/Zoom bleiben unbekannt. Das Original
hat 1600 x 4521 Pixel. Die beiden rechteckigen Ausschnitte sind pixelgleich
zum Original, ohne Skalierung oder Maskierung; Koordinaten und Dateidigests
liegen im Nachweis zu #1048. Sie enthalten keine privaten Adressen, Handles
oder Secretwerte. Für die Wiederverwendung wurden weder Runtime noch Repo
wiederhergestellt und kein neuer Negativlauf gestartet. Die alten Daten sind
nach Maintainerauftrag geschützt archiviert.

Die tatsächlich erwartete Schranke dieses eigenen Negativfalls ist belegt.
Das ist kein vollständiger Golden-/D0-PASS und keine heutige Gesamtbewertung
der Securitykontrollen. Die aktuelle Problemanzeige und der bestehende terminale
SCM-Kommentar unterscheiden den Secret-Gatebefund von nicht zulässigem Healing
und nennen passende nächste Schritte (#890; [Problemdiagnosen](README_technical.md#problemdiagnosen)).
Die Bilder bleiben historische Evidence; eine native Prüfung der neuen
Meldungen erfolgt erst in der gemeinsamen Abnahme #962/#994.

## Settings vollständig erklärt

### Operator-Konfiguration

**Warum ist ein Feld gesperrt?**

- **Documentation Extension und Feature Flags** lassen sich als Administrator im Setup ändern. Im verwalteten Betrieb oben **Admin-Einstellungen bearbeiten** wählen. Änderungen speichern und den Betrieb wieder starten. Öffne Settings erneut und vergleiche den gespeicherten mit dem wirksamen Wert.
- **LLM Default & Fallback und LLM Task Configuration** erlauben einem Operator im Betrieb die Zuordnung bereits eingerichteter Anbieter. Bei einer aufgabenspezifischen Serveradresse bleiben die Standardanbieter und der Anbieter sowie der Zeitplan dieser Aufgabe für den Operator gesperrt. Das Modell der Aufgabe bleibt bearbeitbar. Bei zusätzlichen Zeitplanfeldern muss ein Administrator den Zeitplan ändern.
- **Hostwartung** sperrt das Operator-Routing bis zum Betriebsstart. Während der Einrichtung kann ein Administrator den Prompt im Konfigurationsentwurf bearbeiten. Ein fremder Entwurf kann nur vom zugehörigen Konto geprüft, übernommen oder verworfen werden. Die gesonderte Wiederherstellung durch einen Administrator verwirft den Entwurf. Vorher mit der bearbeitenden Person abstimmen.
- **Laufende oder fortsetzbare Aufträge** können den Wechsel oder das Speichern verhindern. Unter **Workflow** den betroffenen Versuch prüfen. Nach dem Abschluss den Status neu laden und die Änderung wiederholen. Die Meldung beim Speichern gibt Auskunft darüber, ob der Dienst die Änderung angenommen hat.

Im verwalteten Dockerbetrieb öffnet ein angemeldeter Admin unter **Settings → Admin-Einstellungen bearbeiten** den Schreibmodus. Bei einem laufenden oder fortsetzbaren Auftrag nennt das Dashboard den Grund für die Sperre. Im Schreibmodus lassen sich mehrere freigegebene Einstellungen ändern. **Einstellungen übernehmen und Betrieb starten** startet den Dienst mit den gespeicherten Werten. Nach einem Browserneustart ist dieselbe Aktion in Settings erreichbar.

Die Anzeige nennt Prozessmodus, gespeicherten/wirksamen Digest und den
Konfigurationsstatus mit Owner, Version und optionalen Verbindungstests.
`.env`-Secrets fehlen bewusst im Digest. Digestgleichheit ist keine Provider-,
Gate- oder Qualificationabnahme.

Im getrennten Setupmodus sind allgemeine Schreibvorgänge zusätzlich gegen
aktive Ausführungen und parallele Konfigurationsänderungen gesperrt. Ein
Konflikt meldet HTTP 409, ohne die Änderung zu speichern. Die Ersteinrichtung
bleibt auch vor der ersten SCM-Konfiguration möglich; Production erhält
dadurch keine zusätzlichen Schreibrechte.

Ist eine lokale Hostwartung geöffnet, zeigt das Dashboard deren offenen
Moduswechsel beziehungsweise den bestätigten Setupzustand. Eine unterbrochene
Wartung muss über denselben gebundenen Operatorweg fortgesetzt werden; keine
Dashboardaktion hebt sie auf. Nach LLM-/Promptänderungen im bestätigten Setup
heißen die Aktionen **Übernehmen (Setup bleibt aktiv)** beziehungsweise
**Verwerfen (Setup bleibt aktiv)**. Sie starten keinen Productionbetrieb.
Nach gestoppter Projekt-/Toolchainregistrierung zeigt die Wartung den
weiterhin gestoppten Zustand; Setup oder Production verlangen einen
Operatoraufruf. Der erweiterte OCI-Installer koppelt das Protokoll intern an
Stopp, Start und Readiness. Nach Prozessverlust bleibt der dokumentierte lokale
Recoveryweg erforderlich; die Anzeige allein ist kein vollendeter Hostwechsel.

Im Leerlauf öffnet **Settings → LLM Task Configuration → edit** direkt die Aufgabenroute. Die folgenden Schritte für einen ausdrücklich geöffneten Entwurf gelten zum Beispiel bei aktiver Hostwartung im Setup, wenn **Konfiguration bearbeiten** angeboten wird.
Laufende Issues und Wartezustände für Planfreigabe, MANUAL oder erforderliches
Review blockieren; eine fertig reviewte PR braucht nicht erst gemergt zu werden.
Watch/Night/Self können eingeschaltet bleiben. Während der Bearbeitung beginnt
keine neue Arbeit. Speichern im Taskeditor oder bei Default/Fallbacks ändert nur
den gemeinsamen Entwurf. Die Vorschau zeigt Standard-, Schedule- und
Fallback-Routen samt Prompt-Quelle. **Übernehmen und Betrieb fortsetzen**
validiert und aktiviert alles gemeinsam, ohne Dienstneustart.

**Verwerfen und Betrieb fortsetzen** nimmt den Entwurf zurück. Nach Browser-
oder Prozessabbruch bleibt der Modus bestehen; **Vorherigen Stand
wiederherstellen** steht auch einem anderen angemeldeten Administrator
zur Verfügung. Fehler geben die Arbeit nicht frei. **Ausführungsstatus
abgleichen** räumt nur nachweislich verwaiste Prozessausführungen auf; fachlich
wartende Issues und ungeklärte externe Vorgänge bleiben blockierend.

`WRITE_CONFIGURATION` und im lokalen Identitätsmodus eine gültige Sitzung sind erforderlich. Im Legacy-API-Key-Modus authentisiert
der gültige API-Key diese Aktionen; die vorhandenen Leerlauf-, Versions- und
Wirkungsprüfungen gelten weiterhin. Issue-Recovery erfordert `RUN_OPERATIONS` und im lokalen Modus eine gültige Sitzung. Verbindungstests benötigen
zusätzlich `RUN_PROVIDER_PROBES`. Sie prüfen den gespeicherten Entwurf und sind
optional; `provider.validate` ist keine Modellantwort. Fehlgeschlagene Tests
können nur bewusst bestätigt übergangen werden. Benchmarkhinweise blockieren
nie. Promptinhalte gehören zum selben Entwurf; Secrets, Flags und andere Setupbereiche
bleiben außerhalb dieses LLM-Modus. [Details und Recovery](INSTALL_REFERENCE.md#43-dashboard-rekonfiguration-und-produktions-freeze).

### Einrichtung: Required Check, Projekt und Testpolicy

Die Einrichtung enthält auch **Zeitzone (IANA)**, beispielsweise `Europe/Berlin`.
Sie wird in der vorhandenen `config/agent.json` gespeichert; andere Agentwerte
bleiben erhalten. Ungültige Zonen verhindern die gesamte Speicherung. Wie die
übrigen allgemeinen Setupwerte benötigt die Zeitzone den ausdrücklich geöffneten
Setupmodus und wird nach dem Operator-Rückwechsel wirksam. Eine LLM-/Promptsitzung
in Production erteilt dafür keine Schreibberechtigung.

Die **Ersteinrichtung** beginnt mit **1. Repository und Arbeitskopie**. Wähle den Anbieter, trage Serveradresse, Repository und Zugangsdaten ein und klicke auf **Repository prüfen**. Öffne oder schließe die ersten beiden Schritte über ihre Überschrift. Dabei bleiben deine Eingaben im Tab erhalten.

Unter **1. Repository und Arbeitskopie** kannst du zwei Bereiche getrennt öffnen. **Weitere Projekteinstellungen (optional)** bündelt Branch, Workflow-Labels, Prüfweg und CI-Prüfung. Welche Optionen sichtbar sind, hängt von der Installation und dem Ergebnis der Repositoryprüfung ab. Unter **Systemeinstellungen (optional)** findest du Hostport, Protokollstufe und Zeitzone.

Wähle unter **2. Modellanbieter verbinden** in der ersten Zeile den erforderlichen Anbieter. Gib für einen neuen Cloud-Zugang den API-Key ein und klicke auf **Zugang prüfen und speichern**. Bei einem lokalen Anbieter kannst du stattdessen die Serveradresse angeben. Drei weitere Zeilen sind optional. Mit **Weitere hinzufügen** ergänzt du eine Zeile, solange noch ein anderer Cloud-Anbieter verfügbar ist. Speichere jeden gewünschten Zugang einzeln. Nach erfolgreicher Prüfung leert sich das Schlüsselfeld. Der gespeicherte Zugang bleibt erhalten.

Beim Abschluss prüft S.A.M.U.E.L. für den ersten Anbieter das voreingestellte Modell. Die Anfrage kann Kosten verursachen. Die zusätzlichen Zugänge ändern keine Aufgabenrouten. Modell-IDs und Vorschläge findest du später in **Settings → LLM Task Configuration**.

Für die tägliche Arbeit empfehlen wir unter **3. Weitere Konten (optional)** ein Konto mit dem Profil **Operator**. Das Profil **Admin** legt mit einem freien Benutzernamen ein weiteres Administratorkonto mit vollen Rechten an. Das bestehende Konto und sein Passwort bleiben unverändert. Danach folgt **Einrichtung prüfen und abschließen**.

**Repository prüfen** liest Labels, Actions-Dateien und die Branchregel. Bei einem Python-Projekt ohne vorhandene Actions-Dateien zeigt die Einrichtung auf Wunsch eine CI-Vorlage für den eigenen Runner. Erst **Als Pull Request vorschlagen** legt einen eigenen Branch mit der neuen Datei an. Bereits vorhandene CI und der Zielbranch bleiben erhalten. Die spätere Ausführung erfolgt auf dem Runner des Projekts.

Das Formular zeigt den erwarteten Required-Check-Kontext und dessen Quelle.
Ein explizit leerer Wert wird weiter vom Backend abgewiesen; am sichtbaren
Fehlerort stehen Feldname, Ursache und Aufforderung zur Korrektur. Nicht
gespeicherte Eingaben bleiben erhalten. Produktion zeigt Read-only und den
bestehenden Setup-/Production-Wechsel; fehlende Permission erteilt ebenfalls
keine Schreibfreigabe. Secrets werden nicht zurückgelesen.

Bei einer Installation mit Zugangswahl zeigt **Einrichtung → Systemeinstellungen** die konfigurierte Adresse und den Hostport schreibgeschützt an. `samuel doctor` nennt den gleichen Zugang. Prüfe die Erreichbarkeit vom Arbeitsplatz. Bei unverschlüsseltem HTTP können auch Anmeldedaten und Sitzungen mitgelesen werden. Verwende im Betrieb einen geschützten Zugang.

Bei der Docker-Erstinstallation wählst du den Anmeldenamen für dein Dashboard-Konto (Vorgabe `admin`) und vergibst ein Passwort. Der Installer prüft Release und Image automatisch. Im Dashboard wählst du Repository, optional den Branch und den Modellzugang. Mit **Prüfen und starten** wird das Projekt ausgecheckt und der Betrieb gestartet. Der Installer prüft den ausgecheckten Commit und den Projektpfad, bevor er den Betriebscontainer startet. Für einen selbst bereitgestellten Checkout gibt es weiterhin die [technische Projektregistrierung](INSTALL_REFERENCE.md#projekt-im-dashboard-vorbereiten-und-production-ausdrücklich-starten).

Beim Wechsel in den Betrieb kann die Verbindung kurz abbrechen. Das Dashboard prüft den Start weiter. Bei **Installation fehlgeschlagen** zeigt es den gemeldeten Grund an. Bei **Abschluss nicht bestätigt** prüfe das Installationsprotokoll auf dem Dockerhost. Wähle **Betriebsstart erneut prüfen**. Wenn der Host die Felder wieder freigegeben hat, kannst du als Admin korrigieren und **Prüfen und starten** wählen. Nach einer Unterbrechung kannst du den Installer erneut aufrufen.

Die vorhandene Testpolicy steht in `config/eval.json`: explizites `test_cmd`
mit `{test}` hat Vorrang, sonst gelten unterstützte Projektmarker. Missing
oder Invalid blockiert den Doctor-Runnercheck. Der Workflow installiert keine
Projektabhängigkeiten. Die benötigte Python/Pytest-Toolchain im OCI-Betrieb über
`samuel-container toolchain` bereitstellen.
[Setup/Testpolicy](INSTALL_REFERENCE.md#4-dashboardkonfiguration-und-installer-initialisierung),
[OCI-Projekt und Toolchain](INSTALL_REFERENCE.md#91-oci-erstinstallation-auf-einem-leeren-docker-host-970).
Diese Hinweise verwenden dieselben Resolver und Registrierungsmechanismen.
Doctor-PASS ist ein Runnercheck, kein bestandener Candidate-Test oder Human-
Gate-11-PASS. Ein Toolchaineditor wird nicht angeboten.

### Releaseupdate vorbereiten (#1090)

Unter **Settings → Releaseupdate vorbereiten** liest **Lokalen Status laden**
ausschließlich den vorhandenen Runtimezustand. Die Ansicht nennt installierte
Version, Zustand der gebundenen Releasequelle und lokale Workflow-/
Konfigurationsblocker. Sie lädt weder Releases noch SCM-Daten automatisch.
Zum Lesen ist `READ_DIAGNOSTICS` erforderlich. Die Vorbereitung eines Updates verlangt zusätzlich `RUN_OPERATIONS`.

Ein Operator mit `RUN_OPERATIONS` kann eine kanonische Zielversion eingeben und
**Release prüfen und vorbereiten** ausdrücklich auslösen. Die API akzeptiert nur
`version`, keine URLs, Images, Shellbefehle oder Freigabefelder. Sitzungscookies
benötigen den bestehenden CSRF-Nachweis. Die Vorbereitung nutzt den vorhandenen
TUF-/Artefaktbezug, prüft das deklarierte Versions-/Datenkompatibilitätsversprechen
und liest bestehende SCM-Blocker. Sie verändert keine Runtimekonfiguration oder
ConfigurationSession; deshalb ist für diese reine Vorbereitung kein Setupwechsel
nötig und R15a bleibt unverändert.

Das Ergebnis zeigt Zielversion, gebundenen Manifestdigest, Artefaktzahl, bekannte
Blocker und erforderliche Sicherungen: Konfiguration/Secrets, SQLite einschließlich
Identität und Freigaben, Authority-Witness, Evidence/Workspaces, Projekt-/
Toolchainbindung und bisherigen Installer samt Releasequelle. Ändert sich die
Installations-/Quellenbindung, wird die Ansicht als veraltet markiert; nach einem
Dashboardneustart ist ausdrücklich neu vorzubereiten. Eine parallele Vorbereitung
wird abgewiesen. Fehler erzeugen keine erfolgreiche Vorbereitung.

Bei aktueller Vorbereitung ohne bekannte Blocker zeigt die Ansicht den lokalen
Operatoraufruf `bash tools/samuel-container update --target <Release-ID>`.
Er ist im unabhängig geprüften Bootstrap-Paket auf dem Docker-Host mit denselben
Hostrechten auszuführen; ein abweichendes Installationspräfix benötigt dasselbe
`--root`. Das Dashboard führt ihn nicht aus. Die CLI prüft Quelle, TUF, State und
Blocker unabhängig erneut und verlangt eine ausdrückliche Bestätigung. Veraltete,
blockierte oder fehlende Vorbereitung zeigt keinen ausführbaren Vorschlag.
`operator_execution=local_operator_required` und `operator_command` beschreiben
nur diesen Bedienhinweis, keine Freigabe oder erfolgreiche Installation. Der
vollständige [Operatorablauf](INSTALL_REFERENCE.md#kontrolliertes-oci-update-und-gebundene-fortsetzung-1090)
und seine Recovery-/Erstvertrauensgrenzen bleiben maßgeblich.

### Documentation Extension

| Feld | Bedeutung / Speicherung |
|---|---|
| Aktiviert | `config/extensions.json`, `capabilities.documentation.static_claims.enabled`: vorhandene Capability berücksichtigen |
| Erforderlich | `required`: fehlende/deaktivierte/inkompatible Capability blockiert die betreffende Statusauflösung; keine allgemeine Gateauthority |
| Manifestpfad | `manifest_path`: für die Runtime erreichbares Capability-Manifest; kein Download/Fremdcodeimport |
| Gespeichert | `available`, `blocked`, `status`, `reason` der gespeicherten Wahl |
| Wirksam | `effective_*`: beim Prozessstart erfasste Wahl; Neustart nötig |
| Speichern | Bestehende Policy validieren/persistieren; Setup + `WRITE_CONFIGURATION` |

Die Checkbox führt keinen Consumer aus und baut/publiziert kein Wiki.
`samuel-documentation` liest diese Dashboardwahl derzeit nicht. Contract,
Manifest, Request/Result und advisory Grenze:
[Extensionvertrag](EXTENSION_CONTRACT.md#dashboard-documentation-extension-und-wiki).

### Feature Flags, Labels und DLQ

Featureflags zeigen Name, Beschreibung und gespeicherten Wert aus
`config/features.json`. Umschalten sendet `name`/`enabled` an den vorhandenen
Flagendpoint; bei Fehler setzt die UI zurück. Im Schreibmodus zeigt jeder Schalter seinen gespeicherten Wert, im Betrieb den wirksamen Wert.
Der [Runtimekatalog](RUNTIME_REFERENCE.md) listet sämtliche ausgelieferten
Flags. Ein Flag erzeugt keinen fehlenden Adapter, Qualification oder Authority;
Wirkung hängt vom Consumer/Start-/Reloadpfad ab.

**Labels auf SCM synchronisieren** verwendet `/api/v1/setup/labels`,
`RUN_OPERATIONS` und Setupmodus. Der Setuphandler gleicht die Labels aus
`config/labels.json` mit dem Repository ab. Das ist eine reale SCM-Mutation,
keine Planfreigabe oder Issuebeauftragung. Die Aktion verwendet die zuletzt
gespeicherte SCM-Verbindung; nach der ersten Einrichtung ist dafür kein
zusätzlicher Setup-Neustart nötig. Eine unvollständige oder nicht sicher
lesbare gespeicherte Verbindung stoppt die Aktion, statt auf einen alten
Adapter zurückzufallen. Im Production-Modus bleibt die Aktion gesperrt.

Die **Dead-Letter-Queue** enthält Events fehlgeschlagener Subscriber im
vorhandenen JSONL-DLQ-Pfad, nicht SQLite. Die UI liest; Replay ist die CLI-Aktion
`samuel dlq replay <id>`. Sie publiziert erneut und kann Subscriberwirkungen
auslösen. Kein rein lesender Refresh oder Ersatz fehlender Human-/Planbindung.

### LLM Default & Fallback

Default und geordnete Fallbacks werden in `config/llm.json::default`
gespeichert. Unterstützt: `claude`, `deepseek`, `gemini`, `openai`, `openrouter`,
`ollama`, `lmstudio`, `manual`. Kommagetrennte Fallbacknamen werden geprüft;
Dubletten und Default werden entfernt. `SAMUEL_LLM_PROVIDER` kann den
Dateidefault übersteuern. Speichern legt im Konfigurationsmodus zunächst einen Entwurf an.

Die Statuskachel **LLM-Default (Prozess)** und die Settingsanzeige
**Prozessdefault** verwenden die vorhandenen Factoryfacts des gestarteten
Prozesses. **Gespeicherter Default** und **Gespeicherte Fallback-Kette** sind
die Editorwerte aus der Datei. Die Quelle nennt `config` oder `environment`;
`SAMUEL_LLM_PROVIDER` kann den Dateidefault beim Start übersteuern.

Während der Bearbeitung zeigt der Editor den Entwurf; der Prozessdefault bleibt
bis zum gemeinsamen Übernehmen wirksam. Danach zeigt er die neu aktivierte
Factorywahl, sofern kein Environmentoverride gilt. Ein Environmentoverride
wird in der Vorschau ausdrücklich genannt und durch diesen Editor nicht verändert.

Die Kachel ist neutral, bei Neustartbedarf oder fehlendem Default warnend.
`runtime_adapter` bedeutet nur, dass die Factory einen Adapter erzeugt hat;
ohne Factoryfacts gilt `process_configuration` und ausdrücklich kein
Adapter-Nachweis. Weder Zustand noch Keypräsenz/Katalog beweisen einen
erfolgreichen Call. Tatsächliche Current-/Last-Calls im LLM-Tab und das
effektive Taskrouting bleiben getrennte Quellen. Der #999-Fix ist in Main
integriert; die ursprüngliche externe UX-011-Ursache bleibt UNKNOWN.

### LLM Task Configuration

`edit` öffnet eine der fünf konfigurierbaren Tasks `planning`, `implementation`,
`review`, `healing`, `evaluation`. Die ersten vier besitzen Consumer;
`evaluation` hat keinen aktiven LLM-Consumer. Speicherung:
`config/llm/defaults.json::tasks.<task>`. Unbekannte Tasks/Felder werden
abgelehnt; leere Werte entfernen Overrides und fallen auf Defaults zurück.

| Editorfeld / Aktion | Bedeutung und Grenze |
|---|---|
| Provider | Taskoverride; globaler Default, Task und Schedule sind getrennte Auswahlstufen |
| Model | Frei eingebbare Modell-ID mit optionalen Katalog-/Endpointvorschlägen. Unbekannte oder entfernte IDs bleiben erhalten und werden allein deshalb nicht abgelehnt |
| Modellrefresh | Öffentlichen Modellkatalog und optionale Benchmarks getrennt aktualisieren. Nur die Benchmarkabfrage benötigt einen OpenRouter-API-Key. |
| `base_url` | Endpoint aus Sicht der Runtime; Container-`localhost` ist der Container. Ollama/LM Studio benötigen eine erreichbare URL |
| `timeout` | Provider-Requesttimeout in Sekunden; kein Workflow-/TEST-Budget |
| `system_prompt` | Markdowndateiname; `(none)` entfernt Taskoverride, View liest; Promptdatei-Edit speichert im aktiven Konfigurationsmodus zunächst einen Entwurf |
| Sourcebadge | Aufgelöste Quelle: Paket, generischer Operator-, Provider- oder Modelloverride |
| Per-Provider Overrides | Provider → Promptdatei; leere UI-Zeilen nicht speichern, entfernte Zuordnung beim Save entfernen; bestehender Resolver |
| `max_tokens` | Positive ganze Content-Outputgrenze; keine zusätzliche Budgetzulassung |
| `reasoning_reserve` | Nicht negative ganze Zahl; 0 = Providerdefault, nicht Reasoning aus. Explizite Reserve nur OpenRouter, Content-/Modellgrenzen gelten |
| Reasoning-Hinweis | Capability-/Katalogmetadaten, keine garantierte Qualität |
| Kostenhinweis | Optionales advisory Pareto-Angebot geeigneter günstigerer Modelle; kein Wechsel |
| Überqualifiziert-Marge | 0–1 relativ zur Taskschwelle: 0,20 bei Schwelle 50 ergibt 60; keine automatische Routenänderung |
| `temperature` | Samplingwert, tatsächliche Unterstützung adapterabhängig |
| Save | Taskwerte als Entwurf speichern; Konfigurationsmodus + `WRITE_CONFIGURATION`; wirksam nach gemeinsamem Übernehmen |
| Test | Im Konfigurationsmodus optionaler Check des gespeicherten Entwurfs mit `RUN_PROVIDER_PROBES`; Status/Zeit/Version bleiben sichtbar. Kein Modellcompletion-Nachweis |
| Cancel | Editor ohne Save schließen; separat gespeicherte Promptänderungen nicht rückgängig machen |

Keys gehören in den externen Secretpfad, nicht Task-JSON. Benchmarks, Konto,
Call und Qualification unterscheiden. Präzedenz und Defaults:
[LLM-Stack](README_technical.md#8-llm-stack).

### Freie Modelleingabe und optionale Vorschläge

In der **Taskkonfiguration** und im **Schedule** kannst
du eine Modell-ID direkt eingeben. Die Vorschlagsliste ist eine Orientierung,
keine Zulassungsliste. Du musst keinen Vorschlag auswählen. Beim Laden,
Providerwechsel oder Aktualisieren bleibt deine Eingabe erhalten, auch wenn
die ID unbekannt ist oder inzwischen aus dem Katalog entfernt wurde. Erst
bewusstes Übernehmen aktiviert den Entwurf; Konfigurationsmodus, erforderliche
Zugriffsrechte und vorhandene Verbindungstests bleiben bestehen.

Der Hinweis am Feld zeigt, ob der Katalog aktuell, veraltet, fehlend oder nicht
erreichbar ist. Die freie Eingabe funktioniert auch ohne Liste. Die Einrichtung fragt nur die Anbieterzugänge ab. Die Modelllisten für Aufgaben und Zeitpläne nutzen den bestehenden
Modellendpunkt und die Taskeditor-URL. Solche Abfragen benötigen
`provider:probe`; Katalogrefresh benötigt `operations:execute`. Fehlende
Berechtigung sperrt keine freie Eingabe und verleiht keine Speicherrechte.

Bei `llm_response_truncated` mit `length` ist die Antwort unvollständig.
Auch die interne Verarbeitung des Modells kann das Ausgabelimit aufbrauchen.
Steht neben der Aufgabe **Reserve wird nicht angewendet**, zählt die
gespeicherte `reasoning_reserve` nicht zum wirksamen Limit. Bei OpenRouter
und einer Erkennung nur anhand des Namens wähle unter **LLM & Kosten**
**Modelldaten aktualisieren**. Prüfe danach die Modellzuordnung und das
Gesamtlimit. Nur ein erkanntes Reasoning-Modell bei OpenRouter nutzt die
eingestellte Reserve. Bei 4.096 Ausgabetokens und 8.192 aktiver Reserve
beträgt das Gesamtlimit 12.288. Ein höheres Limit kann die Kosten erhöhen.
[Neu planen](DASHBOARD.md#versuch-beenden-neu-planen-oder-technisch-fortsetzen-920)
startet nach der Korrektur einen eigenen Versuch.

Unter **LLM & Kosten** werden **Modellkatalog** und **Benchmarks** getrennt
angezeigt. Ein aktueller Katalog kann mit fehlenden oder fehlgeschlagenen
Benchmarkdaten zusammenfallen. Aktualisieren erneuert auch die Vorschläge
in bereits geöffneten Cloudprovider-Formularen; verspätete Antworten eines
früheren Providers oder Endpoints überschreiben sie nicht. Lokale Listen sind
keine OpenRouter-Kataloge und werden durch diesen Refresh nicht abgefragt.

Katalogeintrag, Benchmarkwert und lokale Endpointliste beweisen keine
tatsächliche Modell-/Kontoverfügbarkeit. Dafür dienen die vorhandenen
ausdrücklichen Verbindungstests beziehungsweise echte Calls. Unbestätigte
Verfügbarkeit bleibt **UNKNOWN**. Routingpriorität, Qualitätsbewertung,
Kostenhinweise und Fallbackregeln bleiben unverändert; Vorschläge ersetzen
niemals automatisch ein Modell.

### Schedule und Systemprompt

Schedulefelder: `active`, `from`, `to`, `provider`, `model`. Zeiten sind
`HH:MM`, auch über Mitternacht. Aktiv benötigt gültigen Provider und nicht
leeres Modell; `active=false` entfernt den gespeicherten Scheduleoverride.
Der Editor hat keine separate Schedule-URL; Modellabfrage benutzt die
Taskeditor-URL. [Runtime-Zeitzone/Präzedenz](README_technical.md#12-routing-schedules-und-budgets).
Auch das Schedulemodell ist frei eingebbar; eine neue Liste ersetzt den
gespeicherten oder gerade eingegebenen Wert nicht.
Schedule ist kein Cronjob und startet keine Issues.

View liest den aufgelösten Prompt, Edit schreibt einen Markdownoverride unter
dem Configverzeichnis, Delete gibt die niedrigere Quellstufe frei. Paketprompts
bleiben erhalten. [Scopes/Auflösung](agents/AGENT_PROMPTS_AND_INSTRUCTIONS.md).
Edit benötigt den exklusiven Konfigurationsmodus und `WRITE_CONFIGURATION`.
Die Ebene (`generic`, `provider:<name>`, `model:<id>`) ist ausdrücklich wählbar.
Bis der aktuelle Inhalt erfolgreich geladen ist, bleiben Textfeld und Schreibaktionen
gesperrt. Überholte Antworten nach Ebenen-/Ansichtswechsel oder Schließen werden
verworfen. Bei einem Ladefehler bleibt der Editor gesperrt; Ebene oder Ansicht
erneut öffnen und den Inhalt prüfen. Auch während Save, Reset und Referenzaktion
bleiben Text, Name, Ebene und Schreibaktionen gesperrt. Eine Ablehnung erhält die
Eingabe; eine alte Schreibantwort verändert keinen neu geöffneten Dialog.
Speichern, Override entfernen und Referenz wiederherstellen verändern den
Entwurf; erst Übernehmen aktiviert ihn zusammen mit den Taskbindungen.
Die Vorschau zeigt Routen, Referenz-/Custom-Kennzeichnung und Prüfsummen.
Gemeinsame Dateien können mehrere Tasks betreffen. Custom-Prompts brauchen
keine zusätzliche Pflichtprobe, übernehmen aber keinen Qualitätsnachweis.
Im Workflowdetail und LLM-Verlauf stehen die tatsächlichen Promptmetadaten;
alte Aufrufe ohne diese Daten bleiben unbekannt. Nach einem Neustart sperrt
eine Abweichung zur Laufbindung den nächsten LLM-Aufruf mit Wiederherstellungs-
beziehungsweise Neustarthinweis. [Vollständiger Vertrag](agents/AGENT_PROMPTS_AND_INSTRUCTIONS.md#referenz-custom-und-laufbindung).
Direkte alte Prompt-Schreibendpunkte bleiben Setup-only.
Die integrierte FD-Härtung öffnet Komponenten unterhalb der expliziten
Configwurzel descriptorrelativ ohne Symlinkfolgen. Nur reguläre UTF-8-Dateien
mit gültigem Markdownbasename werden gelesen; unsichere/unlesbare Kandidaten
werden in der vorhandenen Kaskade übersprungen. Schreiben verwendet einen
privaten exklusiven Stagingpfad und Rename, Delete entfernt nur den benannten
Override. Fehlende sichere Plattformoperationen erzeugen keinen unsicheren
Fallback. Es entsteht kein zweiter Promptresolver. Fehlende optionale Overrides erzeugen
keine Warnung. Tatsächliche Datei-/UTF-8-/Pfadprobleme sowie eine vollständig
erschöpfte Promptkaskade bleiben sichtbar; Probleme/Logs erklären sie als
„Promptkonfiguration prüfen“. Effektive Quelle und Runstatus getrennt lesen.

### Identitäten und Sitzungen

Nur `local_identity` bietet Benutzer-/Session-/Automationverwaltung. Fehlende
Permission bleibt eingeschränkt. Benutzeranlage, Rollen-/Passwort-/Disabled-
Änderungen und Tokenanlage benötigen die vorhandene Adminpermission und eine gültige lokale Sitzung. Mehrere unabhängige Rollen sind möglich, SCM-Labels ersetzen
sie nicht. Sessions einzeln oder mit `REVOKE ALL SESSIONS` widerrufen.
Automation-Tokens: Name, explizite Permissions, begrenzte Lebensdauer; Rohwert
nur bei Anlage, Listen nur Metadaten. Argon2-/Session-/Tokenhashes, Rollen und
Widerrufe liegen in den [Identitytabellen](STATE_STORE.md#tabellen-und-funktion).
Restore kann `recovery_pending` setzen; Recovery verwendet `samuel identity`,
kein neuer OAuth-/SSO-/IAM-Pfad.

Lokale Identity-Ereignisse wie Anmeldung und Rollenänderung laufen über den
Auditpfad des vorhandenen Runtime-Busses und dessen konfigurierte Writer.
Sie erzeugen keine separate unsignierte Fallbackdatei neben der signierten
Runtime-Auditkette.

### Modellzugänge und Transfer-Warnungen

Der Bereich Modellzugänge zeigt die konfigurierten Anbieter. Öffnen und Aktualisieren dieser Ansicht lesen den gespeicherten Stand. Mit der ausdrücklichen Zugangsprüfung ruft S.A.M.U.E.L. den Anbieter auf. Einen zusätzlichen Schlüssel prüfst und speicherst du im Setupmodus. Die laufenden Aufgaben behalten beim Hinzufügen ihre Modellzuordnung.

Transferwarnungen erscheinen bei vorhandenen Privacyhinweisen zu konfigurierten
Providerstandorten. Sie sind technische Information, keine abgeschlossene
DPA-/Transferprüfung. Tatsächliche Deployment-/Datenverhältnisse gehören zur
[Datenschutzvorlage](DSGVO_VVT.md).

## Compliance und Attribution bedienen

Der Compliancebereich verbindet die Frameworklegende mit zwei vorhandenen
Operatoraktionen. Die angezeigten rechtlichen Hinweise sind Produkttexte;
eine Auswahl oder ein Badge ist keine Rechtsprüfung oder Zertifizierung.

| Feld / Anzeige | Quelle, Bedienung und tatsächliche Grenze |
|---|---|
| Deployment-Risikoklasse | `minimal_risk`, `limited_risk`, `high_risk`; gespeichert in `compliance.json`. `SAMUEL_RISK_CLASS` hat Vorrang, die UI zeigt die Quelle und sperrt den Selektor bei Environmentbindung. |
| Externe LLM-Code-Kennzeichnung | `enabled` schreibt `features.json::llm_attribution`; beeinflusst vorhandene externe Attributionsconsumer. Die separate Auditspur bleibt bestehen. |
| Ausführlichkeit | `verbosity` mit `minimal` oder `full`, gespeichert unter `privacy.json::attribution.verbosity`. Ein UI-Save ist kein vollständiger Attributionsnachweis für alle Ausgabepfade. |
| Gesperrt | `locked` folgt der effektiv aufgelösten Produkt-Risikoklasse; `high_risk` blockiert die Attributionsänderung im bestehenden Handler mit 409. Permission und Setupmodus bleiben zusätzliche Voraussetzungen. |
| Teilweise Speicherung | `configuration_partial_persistence` bedeutet: der Flagwrite war bereits erfolgreich, der nachfolgende Privacywrite schlug fehl. Dateistand und Fehler prüfen; kein vollständiger Save-PASS, Neustartbedarf bleibt sichtbar. |

Die Änderung benötigt `WRITE_CONFIGURATION` und einen expliziten Setup-Prozess.
Configstatus, gespeicherte Werte und wirksame Consumer nach dem regulären
Recreate prüfen. Die [API-Referenz](README_technical.md#18-api-endpoints)
benennt Requests, Permission und Antworten.


## Wirkungs- und Nachweisgrenzen

Das Dashboard erteilt keine Human-Planfreigabe, MANUAL-Acceptance, automatische
Issue-Schließung, Qualification oder Human-Mergeauthority. Probes/SCMoperationen
haben eigene Permissions. Die begrenzten Fixes #999/#1000 sind in Main
integriert; reale Host-, Release- und weitergehende Qualificationclaims bleiben
an ihre eigenen Nachweise gebunden. Maßgeblich bleiben
[heutige Issuereste](status/ISSUE_IMPLEMENTATION_MATRIX.md) und das
[Qualification-Runbook](runbooks/TEST_AND_QUALIFICATION_RUNBOOK.md).

## Technische Quellen

`samuel/server.py`, `samuel/slices/dashboard/handler.py`, `data.py`,
`samuel/adapters/api/auth.py`, `samuel/core/identity.py`,
`samuel/core/configuration_mode.py`, `samuel/adapters/llm/factory.py`,
`samuel/slices/setup/handler.py`, `config/auth.json`, `features.json`,
`llm.json`, `llm/defaults.json`, `extensions.json`.

## Reale Aufnahmen aus dem bereitgestellten Bildbestand

Die vom Maintainer bereitgestellten Originale wurden am **13.10.2026** einzeln
visuell geprüft. Die sichtbaren Dashboardkopfzeilen nennen **2.0.0a29**,
Revision **1a1c1f2eeaf3** und Anzeigezeiten am **12.10.2026** in `Etc/UTC`.
Der Aufnahmezeitpunkt von Teilbildern ohne Kopfzeile ist nicht separat belegt;
sie werden über Inhalt und Überlappungen diesem Bildbestand zugeordnet.
Browserkennung, vollständige Installations-/OCI-Bindung und etwaige lokale
UI-Änderungen sind nicht aus den Bildern bestimmbar. Der Quellenreview für
diese Erklärung erfolgte auf Main `fff8f58d320ecf0868f50b440acec5312e91bfca`.
Die Bilder zeigen ihren datierten Stand, nicht automatisch den aktuellen Main.

Der sichtbare Setup gehört zu einem konkreten lokalen Testprojekt; dessen
private Repositoryzuordnung bleibt im Originalnachweis.
Die Workflowdetails zeigen dessen historischen Issue-#1-Block vom **09.10.2026**.
Das separate [Gitea-Beispiel](../technische%20Beschreibungen/README.md#reale-scm-aufnahmen-des-änderungsablaufs)
betrifft ein anderes Repository und eine andere Produktrevision. Diese Quellen
werden nicht zu einem gemeinsamen erfolgreichen Lauf zusammengesetzt.

### Status, LLM und Beobachtung in den Aufnahmen

> ![Reale a29-Statusübersicht mit technischen OK-Anzeigen und fehlender Qualitätsbeobachtung](images/product-captures/dashboard-status-a29.png)
>
> *Statusübersicht der historischen a29-Installation. Technische Anzeigen und Qualitätsbeobachtung haben unterschiedliche Quellen.*

Die grünen SCM-/Health-/LLM-Kacheln beschreiben die jeweilige Anzeigequelle.
Der konfigurierte Provider `deepseek` und das Defaultmodell `deepseek-chat`
sind vom historischen Taskcall `deepseek-v4-pro` zu unterscheiden. Die
LLM-Runtime zeigt **idle und null aktuelle Calls**, während die persistierte
Quality-Matrix einen älteren **unattribuierten** Planningcall enthält. Das
ist keine widersprüchliche Messung derselben Zeit-/Herkunftsgrenze.

| Aufnahme | Sichtbare Aussage / Fachkapitel |
|---|---|
| [LLM-Runtime idle, null Calls/Tokens/Kosten; konfigurierte Auswahl ist kein Call.](images/product-captures/llm-runtime-idle-a29.png) | [LLM Default und wirksame Route](DASHBOARD.md#llm-default--fallback): keine Calls dieser Runtime. |
| [Konfigurierte Taskrouten und Benchmarkhinweise; kein Schedule konfiguriert.](images/product-captures/llm-task-routes-a29.png) | [Taskkonfiguration](DASHBOARD.md#llm-task-configuration): Taskoverrides, Tokenlimits, keine konfigurierte Nachtzeit; `evaluation` ohne produktiven LLM-Consumer. |
| [Modell-/Benchmarkcache; Aktualität ist keine Kontoverfügbarkeit.](images/product-captures/llm-model-cache-a29.png) | [Katalog und Benchmark](DASHBOARD.md#llm-task-configuration): Cache frisch; keine Liveverfügbarkeit oder Taskqualification. |
| [Unattribuierter historischer Planningcall ohne gebundenen Score.](images/product-captures/llm-quality-unattributed-a29.png) | [LLM Quality](DASHBOARD.md#alle-dashboardbereiche): Serien-Calls 0, unattribuiert 1, kein Score. |
| [Leere Token-/Calltabellen; doppelte Quality-Matrix weggelassen.](images/product-captures/llm-empty-metering-a29.png) | [LLM & Kosten](DASHBOARD.md#alle-dashboardbereiche): leere Token-/Calltabellen. |
| [HealthCheck-/ResumePending-Zähler; keine nachgewiesene Resumeausführung.](images/product-captures/runtime-event-counts-a29.png) | [Status](DASHBOARD.md#alle-dashboardbereiche): Zähler, keine nachgewiesene Wiederaufnahme. |
| [Leere Score- und Anomalietabellen.](images/product-captures/runtime-empty-observations-a29.png) | [Status](DASHBOARD.md#alle-dashboardbereiche): leere Score-/Anomalietabellen im Ausschnitt. |
| [Leere SCM-Activity; keine native Zustellung nachgewiesen.](images/product-captures/scm-activity-empty-a29.png) | [Activity](DASHBOARD.md#alle-dashboardbereiche): leere Webhookbeobachtung beweist weder fehlende Konfiguration noch funktionierende Zustellung. |
| [Keine passenden aktiven Probleme; Filter-/Zeitfenstergrenze bleibt sichtbar.](images/product-captures/problems-empty-a29.png) | [Probleme](DASHBOARD.md#alle-dashboardbereiche): keine passenden aktiven Probleme bei den sichtbaren Filtern. |
| [HealthCheck-Log mit aufgeklappten korrelierten Metadaten; begrenzter UI-Ausschnitt.](images/product-captures/audit-log-details-a29.png) | [Logs](DASHBOARD.md#alle-dashboardbereiche): aufgeklappte HealthCheck-Metadaten; begrenzte Auditprojektion. |
| [Technische Einzelchecks OK; keine Golden-Qualification.](images/product-captures/health-checks-a29.png) | [Self-Check](DASHBOARD.md#alle-dashboardbereiche): technische Einzelprüfungen, kein Golden-PASS. |
| [Pixelgleich zusammengesetzte Self-Check-Tabelle mit LLM-Detailfortsetzung.](images/product-captures/self-check-details-a29.png) | [Self-Check](DASHBOARD.md#alle-dashboardbereiche): zusammengesetzte Tabelle; `configured_unverified`, `reachability: not_checked` und separat `live_probe=performed` bleiben unterscheidbar. |

> ![Realer Self-Check: technische Gesundheit OK, Readiness ready, Qualification not_checked](images/product-captures/self-check-summary-a29.png)
>
> *Self-Check derselben a29-Installation: Readiness und Qualification bleiben getrennt.*

**`ready` und `not_checked` stehen hier gleichzeitig.** Readiness ist keine
Qualification. Die detaillierte Probeantwort ist ebenfalls keine erfolgreiche
Planning-/Implementation-/Reviewausführung oder vollständige Isolation.

> ![Realer Issue-#1-Block: Plan und LLM failed, Gesamtstatus blocked, spätere Stages pending](images/product-captures/workflow-plan-blocked-a29.png)
>
> *Historischer Planblock: Stagefehler und Gesamtzustand desselben Issues sind gleichzeitig sichtbar.*

Hier ist **`blocked` der Gesamtzustand**, während `plan` und `llm` jeweils
**`failed`** anzeigen. Grund: `llm_response_truncated (length)`. Ein
abgeschlossener LLM-Call oder Budgetsettlement bedeutet keine erfolgreiche
fachliche Planung. Implementierung, Gates und weitere Stages bleiben pending;
Gate-, Test- und Acceptanceergebnisse fehlen.

| Aufnahme | Sichtbare Aussage / Fachkapitel |
|---|---|
| [Historischer Planningcall, keine Tests/Acceptance; Run endet blocked am 09.10.2026.](images/product-captures/workflow-blocked-evidence-a29.png) | Ein historischer Planningcall, 9.235 Tokens und 0.0034 EUR; keine Tests/Acceptance; Run am 09.10.2026 beendet. |
| [Auditfortsetzung: DiagnosticRaised, Budgetsettlement, Kontext und IssueReady.](images/product-captures/workflow-blocked-audit-a29.png) | Weitere Zeilen desselben Ausschnittbestands: Diagnose, Callabschluss, Budget, Kontext und IssueReady. Nicht nahtlos mit dem vorherigen Bild verbunden. |

### Einrichtung und Settings in den Aufnahmen

> ![Reale Operator-Konfiguration im eingefrorenen Produktionsmodus](images/product-captures/settings-production-freeze-a29.png)
>
> *Eingefrorene Operator-Konfiguration. Die Aufnahme zeigt den gespeicherten und wirksamen Stand, keine Schreibaktion.*

Die Kopfaufnahme zeigt `production`, eingefrorene Konfiguration und gleiche
gespeicherte/wirksame Digests. In anderen Ausschnitten sichtbare Schalter oder
Savebuttons beweisen **keine erfolgreiche Schreibaktion**; Modus, Permission
und Backendantwort behalten den oben beschriebenen Vertrag. Aufnahmen im
Setupmodus, erfolgreicher Speicherung und anschließendem Recreate fehlen. Diese historische Aufnahme zeigt außerdem nicht den später ergänzten exklusiven LLM-Konfigurationsmodus.

| Aufnahme | Sichtbare Aussage / Fachkapitel |
|---|---|
| [Vorhandene Konfiguration, Production-Freeze und passiver Projektzugriff.](images/product-captures/setup-readonly-project-summary-a29.png) | [Einrichtung](DASHBOARD.md#einrichtung-required-check-projekt-und-testpolicy): vorhandene Konfiguration, Required Check und passiver Projektzugriff. |
| [SCM-/Projektfelder; interne Serveradresse geschwärzt.](images/product-captures/setup-project-fields-a29.png) | [Einrichtung](DASHBOARD.md#einrichtung-required-check-projekt-und-testpolicy): SCM/Zielprojekt/Identitäten; interne Serveradresse und private Repositoryzuordnung geschwärzt. |
| [Provider-/Modell-/URL-Eingabe; API-Key ist nur Platzhalter.](images/product-captures/setup-llm-fields-a29.png) | [LLM Default](DASHBOARD.md#llm-default--fallback): DeepSeek, freies Modellfeld und lokale URL; keine Providerprobe belegt. |
| [Speicherbereich und expliziter unbestätigter Save; keine Speicherung ausgeführt.](images/product-captures/setup-save-fields-a29.png) | [Einrichtung](DASHBOARD.md#einrichtung-required-check-projekt-und-testpolicy): Geheimnisplatzhalter und ausdrücklicher unbestätigter Save; kein Save ausgeführt. |
| [Documentation Extension disabled; Auswahl publiziert kein Wiki.](images/product-captures/settings-documentation-extension-a29.png) | [Documentation Extension](DASHBOARD.md#documentation-extension): gespeichert/wirksam disabled; Auswahl ist kein Wiki-Publish. |
| [Featureflags; Auto-Merge und Expected-Head-Qualification ausgeschaltet.](images/product-captures/settings-feature-flags-a29.png) | [Feature Flags](DASHBOARD.md#feature-flags-labels-und-dlq): Auto-Merge und Expected-Head-Qualification off; eingeschalteter Flag belegt keinen fehlenden Consumer. |
| [Labelsynchronisierung als reale SCM-Aktion; nicht ausgeführt.](images/product-captures/settings-label-sync-a29.png) | [Labels](DASHBOARD.md#feature-flags-labels-und-dlq): native Synchronisierung hat SCM-Wirkung; Button wurde für die Dokumentation nicht betätigt. |
| [Leere Dead-Letter-Queue; Replay ist kein rein lesender Refresh.](images/product-captures/settings-dlq-empty-a29.png) | [DLQ](DASHBOARD.md#feature-flags-labels-und-dlq): leer; Replay kann Subscriberwirkungen auslösen. |
| [Default/Fallback-Editor; sichtbarer Button beweist keine Schreibfreigabe.](images/product-captures/settings-default-fallback-a29.png) | [Default/Fallback](DASHBOARD.md#llm-default--fallback): Default deepseek; `openrouter, ollama` im Feld ist kein nachgewiesener ausgeführter Fallback. |
| [Task-/Promptzuordnung mit Paketscope; evaluation ist kein produktiver LLM-Consumer.](images/product-captures/settings-task-prompts-a29.png) | [Tasks](DASHBOARD.md#llm-task-configuration) und [Prompts](DASHBOARD.md#schedule-und-systemprompt): package-Scope; `evaluation` in der Anzeige belegt keinen produktiven LLM-Aufruf. |
| [Legacy-API-Key-Modus; kein local-identity-Cutover nachgewiesen.](images/product-captures/settings-legacy-identity-a29.png) | [Identitäten](DASHBOARD.md#identitäten-und-sitzungen): Legacy-API-Key-Modus, keine lokale Benutzer-/Sessionverwaltung im Bild. |
| [Providercredential-Präsenz und URL-only; keine Schlüsselwerte.](images/product-captures/provider-key-presence-a29.png) | [API Keys](DASHBOARD.md#modellzugänge-und-transfer-warnungen): configured, missing und url_only; nur Variablennamen/URLs, keine Secretwerte. |
| [Transferwarnungen; Kontoguthaben aus dem oberen Bildteil ausgeschlossen.](images/product-captures/provider-transfer-warnings-a29.png) | [Transferwarnungen](DASHBOARD.md#modellzugänge-und-transfer-warnungen): technische Providerhinweise; Kontoguthaben aus dem Original bewusst nicht übernommen. |

### Security, Compliance und Retention in den Aufnahmen

> ![Reale Securityansicht mit abgewiesenem Branchschutz-Read und OWASP-Kategoriezählern](images/product-captures/security-branch-read-denied-a29.png)
>
> *Securityausschnitt mit eingeschränktem Branchschutz-Read und beobachteten Ereigniskategorien.*

Der Branchschutz-Read ist eingeschränkt; das nötige Mindestrecht bleibt unknown.
Das ist kein Nachweis deaktivierter Branchprotection und kein Anlass für
pauschale Adminrechte. Die Kategorie `Cascading Failures` enthält hier
HealthCheck-Ereignisse. Ein Kategoriezähler oder „100% classified“ ist weder
ein bestätigter Angriff noch ein Nachweis behobener Sicherheitsbefunde.
Die historische Beschriftung „Active Risks“ im Bild zählt Kategorien mit
Ereignissen. Die aktuelle Oberfläche nennt diesen Wert deshalb „Kategorien
mit Ereignissen“ und erklärt die Zuordnung direkt im Security-Tab. Weder
Klassifikation noch Zählweise wurden geändert; ein normales `PlanCreated`
kann weiterhin einer OWASP-Kategorie zugeordnet sein. Die datierte Aufnahme
bleibt als Original erhalten.

| Aufnahme | Sichtbare Aussage / Fachkapitel |
|---|---|
| [Leere Schranken-, OTel- und Integritätsereignistabellen.](images/product-captures/security-empty-events-a29.png) | [Security](DASHBOARD.md#alle-dashboardbereiche): keine Schranken-/OTel-/Tamperereignisse im sichtbaren Fenster. |
| [OWASP-Kategorienlegende; beschreibende Zuordnung.](images/product-captures/compliance-owasp-legend-a29.png) | [Compliance](DASHBOARD.md#compliance-und-attribution-bedienen): beschreibende OWASP-Legende; kein Wirksamkeitsbeweis. |
| [Datierter AI-Act-UI-Text und Risikowahl; keine rechtliche Abnahme.](images/product-captures/compliance-ai-act-ui-a29.png) | [Compliance](DASHBOARD.md#compliance-und-attribution-bedienen): historische UI-Formulierungen und Limited-Risk-Auswahl; keine Rechts- oder Zertifizierungsaussage dieser Dokumentation. |
| [Vier advisory Framework-Mappings.](images/product-captures/compliance-framework-mappings-a29.png) | [Framework-Mappings](COMPLIANCE_FRAMEWORK_MAPPINGS.md): OWASP, AI Act, GDPR und CRA jeweils advisory. |
| [Externe LLM-Kennzeichnung und Ausführlichkeit; keine Savewirkung belegt.](images/product-captures/compliance-attribution-a29.png) | [Attribution](DASHBOARD.md#compliance-und-attribution-bedienen): externe Kennzeichnung an/full; separate Auditspur, keine Save-/Vollconsumerabnahme. |
| [Not-Aus aktiv, Pending Review 29 und report_only_pending_review; keine Löschung.](images/product-captures/retention-report-only-a29.png) | [State/Retention](STATE_STORE.md): Not-Aus aktiv, Pending Review 29, report_only_pending_review; keine Löschung nachgewiesen. |

### Fehlende Zustände und gezielte Folgeaufnahmen

Die folgenden Beispiele stammen aus unterschiedlichen Installationen. Die Freigabekarte und die fünf Abschlussansichten vom 19. Oktober gehören zusammen. Sie belegen den damaligen Stand. Die Sichtprüfung, der aktive Modellaufruf und die Darstellung im heute angemeldeten SCM lassen sich daraus nicht ableiten. [Ansichten und Nachweise](../documentation-draft/de/operations/dashboard.md)

Die folgende Aufnahmeplanung folgt der **echten** Statusreduktion in
`samuel/core/workflow_outcome.py`, den Dashboardprojektionen
`_derive_workflow_issue_state`, `_classify_run_final_status`, den Stage-
Ableitungen in `samuel/slices/dashboard/data.py` und der UI in `samuel/server.py`.
Zustände werden nicht für eine vermeintlich vollständige Bildserie erfunden.

| Zustand / Übergang | Im Bildbestand vorhanden? | Passende echte Folgeaufnahme |
|---|---|---|
| `blocked` / PlanBlocked | Ja, Issue #1; Grund und Zeitpunkt sichtbar. | Bereits aufgenommen; getrennte aktuelle Regression wäre ein eigener Nachweis. |
| Stage `failed` | Ja, plan/llm im gleichen Block. | Kein zusätzliches globales `FAILED`-Badge behaupten. |
| `running` / aktiver LLM-Call | Nein; aktuelle Callansicht ist idle. | Tatsächlich aktiven gebundenen Call mit Task/Modell/Attempt und Zeit aufnehmen. `ready`, `planned`, `implemented` sind eigene Issueprojektionen. |
| `manual_pending` | Nein. Das Gitea-Beispiel hat sechs maschinelle Kriterien. | Eigenes tatsächlich wartendes MANUAL-Kriterium mit AC-ID/Contract/Head sowie spätere echte Humanfortsetzung aufnehmen. |
| `pr_created`, `reviewed`, `merged` im Dashboard | Die datierten Abschlussansichten zeigen `merged` und die abgeschlossenen PR- und Reviewstufen. | Für den heutigen Stand bleibt die zusammengehörige native Ansicht von PR, Review und Übernahme zu prüfen. |
| `aborted` | Nein. Der Reducer kennt es; die Issueübersicht projiziert terminale Abbrüche als blocked. | Detail/Run/Audit einschließlich WorkflowAborted und kausalem Grund aufnehmen; kein fremder FAIL übertragen. |
| `eval_failed`, `incomplete` / Trend `failed` | Nein; dies sind Run-/Trendprojektionen, kein allgemeiner Workflowstatus `failed`. | Betroffene tatsächliche Runliste bzw. zwei passende terminale Runs aufnehmen. |
| Gate- und Kriterienbefunde | Der Negativfall vom 5. Oktober zeigt die Sperre durch `diff_secret_scan`. | Dieses Bild erklärt weder einen Gate-11-Fehler noch eine wartende Sichtprüfung. Die jeweiligen Einzelbefunde am betroffenen Kandidaten lesen. |
| Setup-Schreibfreigabe, Restart erforderlich und wirksamer neuer Stand | Nein; Bilder zeigen production/Freeze. | Nur einen tatsächlich autorisierten Setup→Save→Recreate-Vorgang mit getrennten Readbacks dokumentieren. |
| Aktive Problemdiagnose, SCM-Delivery und echte Recovery | Nein; Tabellen/Queues sind leer. | Vorhandene reale Diagnose/Delivery/Recovery samt Quelle, Zustand und Handlung aufnehmen. |

Für diese Bildintegration wurde kein Workflow, Providerprobe, Hooktest,
DLQ-Replay, MANUAL-Receipt oder Merge ausgelöst. Die Tabelle benennt fehlende
Aufnahmen, nicht automatisch fehlende Implementierungen. Es wurden keine
synthetischen Beispielzustände erzeugt. Ein späteres UI-Beispiel aus Testdaten
muss ausdrücklich „BEISPIEL / SYNTHETISCHE DATEN“ heißen und getrennt von
realen Aufnahme- und Qualificationclaims bleiben.

### Herkunft und Verarbeitung der Aufnahmen

Alle **37** PNG-Originale aus dem bereitgestellten Ordner `docs/raw_bilder`
wurden einzeln gelesen und bleiben am Quellort unverändert. Die **29**
Dashboardoriginale werden hier zugeordnet, die **8** SCM-Originale in der
[Pipelinebeschreibung](../technische%20Beschreibungen/README.md#reale-scm-aufnahmen-des-änderungsablaufs).
Veröffentlicht werden verlustfreie PNG-Ausschnitte mit ursprünglichen Pixeln,
ohne Skalierung, Rekonstruktion oder nachgestellte UI. Explizite Ausnahme:
opaque Maskierung interner Serveradressen, privater Repositoryzuordnung
und persönlicher Maintainerhandles.
Kontoguthaben werden durch Ausschnittwahl ausgeschlossen. Actorrollen, Candidate-/Contract-/Policybindungen und Ergebniszeilen bleiben für
die fachliche Zuordnung erhalten. Browser-/Aufnahmemetadaten fehlen weiterhin.

Die Self-Check-Scrollteile sind über ein **27 × 1.526 Pixel** großes identisches
Band verbunden; jede Zeile außerhalb der entfernten Doppelung stammt aus
einem Original. `systemtiers.png` ist ein pixelgleich überlappender Ausschnitt
der Statusaufnahme und wird nicht nochmals publiziert. Die Quality-Matrix
aus `diverse.png` wiederholt die bereits separat gezeigte LLM-Quality-Aussage;
hier wird nur der unterschiedliche Meteringteil verwendet. Andere
Scrollansichten bleiben getrennt, wenn kein durchgehender Anschluss belegt ist.

| Originaldatei(en) | Zuordnung und verwendete Teile |
|---|---|
| `Status.png`, `systemtiers.png` | Statusübersicht; System-Tiles als Doppelung erkannt. |
| `statusanzeigen.png`, `llm_task_routing.png`, `open_router_datenloader.png` | LLM-Runtime, konfigurierte Routen und Katalogzustand. |
| `llm_quality.png`, `diverse.png`, `diverse2.png` | Qualitätsserien, Metering, Eventzähler und leere Beobachtungen. |
| `scm_activity.png`, `Problems.png`, `Logs.png` | Activity, Problemfilter und aufgeklappte Auditmetadaten. |
| `Plan_Blocket_Workflow_1.png`, `_2.png`, `_3.png` | Gesamtblock, Stagefehler, historischer Call/Run und Auditfortsetzung; keine nahtlose Gesamtsicht behauptet. |
| `Einrichtung1.png`, `Einrichtung2.png` | Read-only-Zusammenfassung, SCM/Projekt sowie LLM- und Savefelder; Serveradresse und private Repositoryzuordnung maskiert. |
| `settings1.png` | Production-Freeze und deaktivierte Documentation Extension. |
| `settings2.png` | Featureflags und Labelsynchronisierung getrennt ausgeschnitten. |
| `settings3.png` | DLQ, Default/Fallback, Tasks/Prompts und Legacy-Identity jeweils eigener Ausschnitt. |
| `settings4.png`, `API-KEYS-Status.png` | Transferwarnungen und separate Keypräsenz; Guthaben nicht übernommen. |
| `security_1.png`, `Security_2.png` | Branchschutz-/Kategoriedarstellung und leere Ereignistabellen. |
| `OWASP1.png`, `OWASP2.png` | OWASP-Legende; die zweite Datei zeigt tatsächlich AI Act, Frameworks und Attribution, nicht eine zweite OWASP-Tabelle. |
| `Retention.png`, `heald_Check.png` | Report-only-Retention mit Not-Aus sowie technische Healthchecks. |
| `selv_check_1.png`, `selv_check_2.png` | Self-Check-Zusammenfassung und pixelgleich zusammengesetzte Detailtabelle. |

Die Aufnahmen zeigen bestimmte Zustände. Für die Bedienung zählt der
installierte Stand mit den verfügbaren Rechten und Einstellungen.

## Datierte reale Dashboardaufnahmen

Die folgenden anklickbaren Aufnahmen erläutern gespeicherte und wirksame
Konfiguration sowie die Grenzen von Statusanzeigen. Es sind echte
Chromium-Aufnahmen vom **10.10.2026** aus einem Installationstest mit
synthetischer lokaler Konfiguration, keine Darstellung eines heute vollständig
qualifizierten Releases oder erfolgreichen Issue-to-Merge-Laufs.

Quelle: installiertes OCI-Image
sha256:90e9d892eb175892bed796ceacc8319248b15af1986250bfb05c8b3fccb224e2,
mit schreibgeschütztem UI-Quelloverlay
271a20701b97cf000433b0ece60dc811a53772ca. Die sichtbare Buildrevision
1a1c1f2 gehört zum darunterliegenden Image; der Overlay-Commit bezeichnet
die tatsächlich verwendeten UI-Quellen. Keine Provider-/SCM-Anfrage und kein
Workflow wurden für diese Aufnahmen ausgeführt. Die Originalaufnahmen bleiben
unverändert: nach Sichtprüfung keine Schlüsselwerte oder personenbezogenen
Identitäten, daher keine Maskierung, Retusche oder Ausschnittänderung.
Pflegezuständigkeit: repository-maintainers.

| Reale Aufnahme | Sichtbare Aussage und Grenze |
|---|---|
| [Settings im eingefrorenen Produktionsmodus](images/dashboard-settings-2026-10-10.png) | Operatorbanner und deaktivierte Einstellungen zeigen den Freeze. Gespeicherter Default und effektiver Prozessdefault sind hier beide deepseek; Testmodell-/Providernamen beweisen keinen API-Aufruf. „Adapter erzeugt“ ist kein Nutzungsnachweis. |
| [Status ohne SCM-, Call- oder Score-Nachweis](images/dashboard-status-2026-10-10.png) | SCM ist getrennt, Health zeigt Fehler, LLM-/Callbereiche und Score-History sind leer. Leere Tabellen sind kein PASS; passive Qualitätsbeobachtung schafft keine Freigabeauthority. |

Die wesentlichen Aussagen stehen in der Tabelle und in
[Wirkungs- und Nachweisgrenzen](DASHBOARD.md#wirkungs--und-nachweisgrenzen) auch ohne Bild.
Für den fachlichen Änderungsablauf zeigt der
[technische Überblick](TECHNICAL_OVERVIEW.md#visueller-prüfzusammenhang)
ein getrennt gekennzeichnetes Erklärdiagramm. Vollständige native SCM-Aufnahmen
von Issue, PR, Review und tatsächlichem Human Merge bleiben ein anderer
Nachweis; diese Dashboardbilder ersetzen sie nicht.

Die Abbildungen zeigen den jeweiligen Aufnahmezeitpunkt. Die Sichtbarkeit
der Einstellungen kann je nach Rolle und Konfiguration abweichen.

## Historische Dashboardbilder

**HISTORICAL — Illustrationen aus Juni/Juli 2026.** Letzter gemeinsamer
Bildbestand-Commit: `7fc456e2352a4022ade3309f464c7ebf66185371` (01.07.2026).
Die Bilder und die Tour bleiben als historische Darstellung erhalten. Sie
belegen weder die heutige Rollen-/Production-Schreibsperre noch aktuelle
Routen, Modelle, Workflowzustände oder einen Golden-/D0-PASS. Insbesondere
zeigen die alten Settingsbilder editierbare Felder ohne heutigen Betriebsmodus.

- [Frühere Dashboardtour](demo/dashboard-tour.gif)
- [Früherer Workflow-Drilldown](demo/workflow-drilldown.png)
- [Früheres LLM-Routing](demo/llm-routing-night.png)
- [Frühere LLM-Konfiguration](demo/settings-llm-config.png)

Aktuelle Bedienung und Aussagegrenzen stehen in
[Dashboard-/Konfigurationsreferenz](README_technical.md) und
[INSTALL](INSTALL.md).

Die Repositoryprüfung zeigt den Actions-Job der konfigurierten PR-Pflichtprüfung. Bei einem fehlenden oder ausgeschalteten passenden Runner nennt sie die benötigten Labels und die Actions-Einstellungen des Zielrepositorys. Derselbe Befund steht unter Diagnose und in `samuel doctor`. Ein erfolgreicher älterer Job trägt seinen Commit. Bei externer CI, dynamischer Labelauswahl oder fehlendem Lesezugriff bleibt die Zuordnung offen.

Gitea listet Repository-Runner getrennt von zentral registrierten Runnern. Wenn ein zentraler Runner vorgesehen ist, kannst du nach dem Hinweis die Einrichtung mit offenem CI-Nachweis fortsetzen. Die SCM- und Modellzugangsprüfung bleiben aktiv. Der PR braucht weiterhin seinen erfolgreichen Pflichtjob.
