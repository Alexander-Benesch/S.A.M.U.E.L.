# Produktversion und Kompatibilität

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Einrichten und betreiben](../index.md) → [Betriebsreferenzen](index.md) → **Produktversion und Kompatibilität**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 57ad236e1b7d6d9e575435c87a8f7a8d556e3492 -->
<!-- Originaldatei: docs/VERSIONING.md -->

Fachauszug aus `docs/VERSIONING.md`.

Eine Versionsnummer allein beantwortet noch nicht, ob eine Installation auf dieses Release wechseln kann. Dafür braucht der Betreiber die installierte Version und die zulässige Herkunft, die im Zielrelease angegeben ist. Die Handlungsschritte stehen unter [Setup, Wartung und Versionswechsel](../maintenance.md).

<!-- Anfang Originaltext -->

Der native Commit `f1cfce366aaea48a977bd387d87fbb170ba883fd` trägt das annotierte Tagobjekt `887fd3c8d7a3b62f37ea73f2ee3a77968a9fc797`. Der öffentliche Quellstand `f092d7894bd40fee3375747cd203738457930b8c` trägt das Tagobjekt `2a26508ed7fe1eb1e6fc80f885fec42f96c455e0`. Die Tag-CI 1804 bestand einschließlich Release-Gate. GitHub-Release-ID `473090794`, Gitea-Release-ID `61`. Das Manifest hat SHA-256 `b5423ed9abf8586f6ad189048a3974f4426cb96d19bfb5dcf89d9e1a82549e8b`. [Release und Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a54/release-manifest.json)

## Release für eine neue Testinstallation

Für neue Testinstallationen empfehlen wir das öffentliche Docker-Image **v2.0.0a58**. Den Installer aus dem GitHub-Release auf dem Docker-Host ausführen. [Installationsanleitung](../../getting-started/install.md#öffentliche-alpha-auf-einem-docker-host-installieren)

## Produktversion

S.A.M.U.E.L. verwendet die Bedeutung von `MAJOR.MINOR.PATCH` nach Semantic
Versioning und die kanonische Python-Schreibweise nach PEP 440:

| Stufe | Beispiel | Bedeutung |
|---|---|---|
| Alpha | `2.0.0a7` | Funktionsumfang und öffentliche Verträge können sich noch ändern; bekannte Release-Lücken sind zulässig und werden sichtbar geführt. |
| Beta | `2.0.0b1` | Der Funktionsumfang der 2.0-Linie steht; beworbene Kernpfade und unterstützte Installationswege sind nachgewiesen. |
| Release Candidate | `2.0.0rc1` | Keine bekannten Release-Blocker; Änderungen beschränken sich auf Validierung und Korrekturen. |
| Final | `2.0.0` | Die dokumentierten öffentlichen Verträge und die veröffentlichte Supportpolitik gelten verbindlich. |

PEP-440-Vorabkennungen enthalten keinen SemVer-Bindestrich. S.A.M.U.E.L.
behauptet daher nicht, dass `2.0.0a3` syntaktisch eine vollständige
SemVer-2.0.0-Version ist. SemVer bestimmt die Bedeutung der drei
Release-Komponenten; PEP 440 bestimmt die veröffentlichte Python-Version und
ihre Reihenfolge `aN < bN < rcN < final`.

### Kompatibilität vor der ersten stabilen Version

Bis zur ersten stabilen Produktversion besteht für S.A.M.U.E.L. keine
Rückwärts- oder Abwärtskompatibilitätspflicht (Betreiberentscheid in #1140).
Jede Alpha darf eine Neuinstallation voraussetzen. Das gilt für CLI und API,
Konfiguration, gespeicherte Daten, Migrationen und Legacy-Pfade. Alte
Produktversionen oder Tests allein begründen keine Pflicht, frühere Formate
weiter zu lesen, einen Fallback zu pflegen oder einen Upgradepfad abzunehmen.
Bei der Festlegung der ersten unterstützten Ausgangsversion ist der Erhalt von
Konfiguration und Betriebsdaten ausdrücklich zu berücksichtigen.

Für die Issue-Triage (#1091) zählt der heutige Anwendungsfall. Besteht er fort,
das Abnahmekriterium am aktuellen Produktpfad prüfen. Ist er durch eine
Codeänderung entfallen oder ersetzt, die Änderung belegen und das überholte
Kriterium streichen. Hat das Issue damit keinen aktuellen Gegenstand mehr,
es als überholt schließen. Eine ausgefallene historische Abnahme behält ihren
damaligen Prüfstatus.

### Änderungsregeln

Die folgenden Kompatibilitätsregeln für öffentliche Verträge gelten ab einer
stabilen Produktzusage. Für Vorabstände gilt der vorstehende Abschnitt.

- **MAJOR** steigt bei einer inkompatiblen Änderung eines veröffentlichten
  öffentlichen Vertrags.
- **MINOR** steigt bei rückwärtskompatiblen Funktionen oder Erweiterungen
  eines öffentlichen Vertrags. Eine angekündigte Deprecation wird spätestens
  hier dokumentiert.
- **PATCH** steigt bei rückwärtskompatiblen Fehler-, Sicherheits- und
  Dokumentationskorrekturen ohne neuen verpflichtenden Vertrag.
- Während einer Vorabserie wird für jeden veröffentlichten Stand die laufende
  Kennung erhöht. Ein Tag wird niemals verschoben oder durch einen neu
  gebauten Inhalt ersetzt.

Als öffentliche Verträge gelten die dokumentierte CLI einschließlich
Exitcodes, REST-Pfade und Payloads innerhalb ihrer API-Version, ausgelieferte
Konfigurations- und Workflow-Schemata, ausdrücklich dokumentierte
Plugin-/Port-Erweiterungspunkte sowie zugesagte persistierte Formate. Interne
Slices, private Attribute und nicht dokumentierte Hilfsfunktionen sind keine
öffentliche API. Eine eigene Schema-Version kann eine Migration innerhalb
einer Domäne ermöglichen; sie hebt eine dadurch verursachte inkompatible
Änderung der veröffentlichten Produktzusage nicht automatisch auf.

## Unabhängige Versionsdomänen

Für versionsübergreifende Produktzusagen gilt die
[Regel für Vorabversionen](#kompatibilität-vor-der-ersten-stabilen-version).

| Domäne | Heutige Kennung / Quelle | Verantwortlicher Vertrag | Änderungsregel |
|---|---|---|---|
| Produkt | dynamisches `[project].version`; strikter `v<Version>`-Produkt-Tag über `setuptools-scm`, in installierten Paketmetadaten materialisiert | Release-Maintainer, #479/#488 | genau eine wirksame Authority; Phase-Tags sind ausgeschlossen, metadatenloser Nicht-Release-Fallback ist `0+unknown` |
| Build-Identität | vollständiger Commit-SHA, bei lokalen Entwicklungsständen optional Dirty-State | `samuel.build_info`, Build-/Release-Prozess | bleibt getrennt von der Produktversion und bindet Artefakte an den Quellstand; keine volatile Buildzeit als Identität |
| REST-API | Pfadpräfix `/api/v1` | API-Handler und dokumentierte Payloads | inkompatible Änderung benötigt eine neue API-Hauptversion oder eine Migration; kein Produkt-Gleichlauf |
| Event-Schema | `event_version` je Event plus Upcaster | Core-Eventvertrag/Audit-Adapter | Schemaänderung erhöht die Eventversion; lesbare Altstände werden migriert oder ausdrücklich nicht unterstützt |
| Acceptance-/Evidence-/Policy-Schema | jeweiliges `schema_version`, Policy-Version und Digest | Acceptance-, Gate- und Evidence-Vertrag | Änderungen folgen dem jeweiligen Parser-/Migrationsvertrag und bleiben commitgebunden |
| Konfiguration und Workflows | ausgelieferte JSON-Struktur; nicht überall eigene Schema-ID | jeweilige Config-/Workflow-Validierung | kompatible Ergänzungen oder dokumentierte Migration; bis zu einer eigenen Schema-ID ist die Produktversion der äußere Kompatibilitätsvertrag |
| Persistierte Run-/Audit-Daten | Eventformate, SQLite-Schema v10, Witness und Restore-Sentinel | ADR-0482, Audit-/Persistenzvertrag | Gebundene Beobachtung, sichere Finalisierungsgrenzen und Restore/Reconcile sind implementiert; reale Crash-/Retention-/Capabilityqualification bleibt #962. Keine LLM-Rundenrekonstruktion oder Cross-Release-Zusage |
| Architektur und Dokumente | z. B. „Architektur V2.1“, Dokumentstand | Dokumentverantwortliche | beschreibt die Revision des Dokuments/Modells, nicht den Produkt-Release |
| Capability-Matrix | `schema_version` der Matrix | Claims-to-Code-Audit | Parser-/Schemaänderung unabhängig von der Produktversion; geprüfter Commit und Quelldigest bleiben Pflicht |
| Prompt und Modell | Prompt-Hash/-Version, Provider-Modell-ID | LLM-/Audit-Konfiguration | als Laufzeit-Evidence pro Call; kein Produktversionsersatz |
| Fremdformate/-APIs | z. B. SARIF `2.1.0`, GitHub-API-Version | jeweilige externe Spezifikation | folgt dem Fremdvertrag und wird niemals wegen eines Produkt-Releases umnummeriert |

Keine dieser Kennungen wird pauschal an die Produktversion gekoppelt.
Insbesondere sind „Architektur V2.1“, `/api/v1`, `event_version=1`, SARIF
`2.1.0` und ein Modellname keine widersprüchlichen Produktstände.

## Sichtbarkeit und Build-Identität

#489 leitet Paketmetadaten, `samuel.__version__`, `samuel --version`,
Dashboard und produktbezogene Audit-Attribution aus demselben normalisierten
Produktstand ab; #488 speist diese Paketmetadaten aus dem strikten Produkt-Tag
beziehungsweise dem daraus abgeleiteten Dev-Stand. `samuel doctor` und der
Dashboard-Status führen die vollständige Commit-Revision als separates Feld.
Die auth-freie Dashboard-Shell rendert die HTML-escaped Produktversion bereits
serverseitig aus derselben Paketmetadatenquelle; ihre Sichtbarkeit hängt damit
nicht vom API-Key-Dialog oder JavaScript-Statusabruf ab. Voll-SHA, Dirty-State
und Betriebsdaten bleiben auf dem authentifizierten Statuspfad. Quell-Checkouts
ermitteln die Revision am Repository, das das geladene Paket enthält;
paketierte Deployments können den beim Build verifizierten Voll-SHA über
`SAMUEL_BUILD_REVISION` und einen Dirty-State über `SAMUEL_BUILD_DIRTY`
übergeben. Ungültige oder fehlende Revisionen bleiben ausdrücklich nicht
verfügbar. API-, Event-, Dokument-, Prompt-, Modell- und
Fremdformatversionen bleiben unverändert in ihrer eigenen Domäne.

## Support und Python-Kompatibilität

Unterstützt sind nur Produktlinien, die `SECURITY.md` ausdrücklich als
veröffentlicht und unterstützt aufführt. Für Vorabversionen wird höchstens der
neueste ausdrücklich gelistete Stand unterstützt; `main` erhält Entwicklungs-
und Sicherheitskorrekturen, aber keine eigene Backport-Zusage. Eine neue
Veröffentlichung aktualisiert `SECURITY.md` bewusst.

Die unterstützte CPython-Spanne ist ein eigener Laufzeitvertrag. Der Quellstand deklariert `>=3.12`. Die Required CI prüft CPython **3.12.14 und 3.14.7**;
Lint, Typprüfung und Releaseprüfung laufen weiterhin auf 3.12.14. Dazwischen-
liegende Reihen sind aufgrund des Bereichsoperators installierbar, werden
aber nicht als einzeln CI-geprüft behauptet. Python 3.10 gehört nicht zur neuen
Supportmatrix. Die OCI-Referenz nutzt den per Digest gebundenen Python-3.12-
slim-Stand (aktuell geprüft: 3.12.15, Debian 13); Patchversion und
`linux/amd64`-Manifest stehen im bestehenden Container-Lockvertrag.

Seit a30 benötigen lokale Wheel-/venv-/Quellinstallationen Python >=3.12; eine neue Umgebung mit
passendem Interpreter verwenden, keine bestehende venv in-place umdeuten.
Beim OCI-Weg liefert das neue Image Python; auf dem Dockerhost ist weiterhin
kein eigener Pythoninterpreter nötig. Corewechsel, selektiver Restore,
Auditkey/Kettenpaar und State-/Mount-/Authoritygrenzen bleiben die bestehenden
[Installationsverträge](../../getting-started/quellen/install.md#corewechsel-frische-installation-und-selektiver-restore-985).
Ein Interpreterwechsel verleiht weder State-Migration noch einen Golden-/D0-
oder rückwirkenden Abnahme-PASS.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Setup, Wartung und Versionswechsel](../maintenance.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#produktversion-und-kompatibilität) |
