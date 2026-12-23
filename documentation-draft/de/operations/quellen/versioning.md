# Produktversion und Kompatibilität

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Einrichten und betreiben](../index.md) → [Betriebsreferenzen](index.md) → **Produktversion und Kompatibilität**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 70b78c145d62227f71631a053940cd5ef7047c37 -->
<!-- Originaldatei: docs/VERSIONING.md -->

Fachauszug aus `docs/VERSIONING.md`.

Eine Versionsnummer allein beantwortet noch nicht, ob eine Installation auf dieses Release wechseln kann. Dafür braucht der Betreiber die installierte Version und die zulässige Herkunft, die im Zielrelease angegeben ist. Die Handlungsschritte stehen unter [Setup, Wartung und Versionswechsel](../maintenance.md).

<!-- Anfang Originaltext -->

Das annotierte Gitea-Tag `v2.0.0a59` mit Tagobjekt `ee1d53f1df666ea1435bd243e933ec584dafeb6b` bezeichnet `468aeb89c93436c064d762642edbe0dd2e59c666`. Die Main-CI #1836 und die Tag-CI #1837 einschließlich Releaseprüfung bestanden. Gitea-Release-ID `66`, GitHub-Release-ID `481671365`. Der [öffentliche Quellstand](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/6845bb822d220ecaf13a81ac59bdadb766323d00) trägt das Tagobjekt `53358e2072801f4a72018ae4c08bc23f40cee2ad`.

Die beiden Releases liefern dieselben 13 Dateien aus. Der erneute Download bestätigte die SHA-256-Werte. Die Prüfsumme des [Manifests mit Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a59/release-manifest.json) ist `1ce3e9eb6d408f95488c0b68568d8aa72495b7ee3048fcdbffaf5119f3ae373f`, die des Installers `b95d376d3962b8a164169e2f4d8d9f287b1a687c9f18e45e8bcda08d8095564e`. Der anonyme Abruf des Images bestätigte `sha256:70e393dac7db918b65cc6f19bf0efae3eabb7ab9f10f56a8d242fec756e099be`.

Der erste Betriebsstart von v2.0.0a59 gelang im Test trotz eines vorhandenen Issues mit `status:wip`. Das Dashboard meldete den erfolgreichen Abschluss. Der Wechsel zurück zur Administration blieb bei diesem Issue gesperrt. Alle sechs Test-Issues blieben unverändert. Die Prüfung verwendete ein isoliertes Gitea und einen lokalen Modelltestdienst. Die persönliche Betreiberabnahme, ein produktiver Modellauftrag und die vollständige Golden-D0-Qualifikation nach #658 stehen aus.

Der native Commit `aa526af4ca18302bc9ce84e5488efaf96127b756` trägt das annotierte Tagobjekt `83f64c374f05cebc051f5d1c4e87080cde53c08e`. Der öffentliche Quellstand `b1204cd988c60dc7c5878efd674fd7da626a7e23` trägt das Tagobjekt `46e49e32e391586244641e9bb0bce6660706ddee`. Die Tag-CI 1813 bestand einschließlich Release-Gate. GitHub-Release-ID `473318679`, Gitea-Release-ID `63`. Das Manifest hat SHA-256 `c6c5ef9cd84b091af10882d387b35c2ac04cfe0d204d531c5797cf016bb12f5f`. [Release und Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a56/release-manifest.json)

Der native Commit `f1cfce366aaea48a977bd387d87fbb170ba883fd` trägt das annotierte Tagobjekt `887fd3c8d7a3b62f37ea73f2ee3a77968a9fc797`. Der öffentliche Quellstand `f092d7894bd40fee3375747cd203738457930b8c` trägt das Tagobjekt `2a26508ed7fe1eb1e6fc80f885fec42f96c455e0`. Die Tag-CI 1804 bestand einschließlich Release-Gate. GitHub-Release-ID `473090794`, Gitea-Release-ID `61`. Das Manifest hat SHA-256 `b5423ed9abf8586f6ad189048a3974f4426cb96d19bfb5dcf89d9e1a82549e8b`. [Release und Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a54/release-manifest.json)

## Release für eine neue Testinstallation

Für **v2.0.0a61** den Installer aus dem GitHub-Release auf einem frischen Linux/amd64-Docker-Host ausführen. [Installationsanleitung](../../getting-started/install.md#öffentliche-alpha-auf-einem-docker-host-installieren)

**Installationsnachweis für v2.0.0a61 · 23. Dezember 2026**

Die [öffentliche Alpha v2.0.0a61](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61) wurde auf Ubuntu 24.04.5 mit Docker 29.8.2 und Compose 5.6.0 frisch installiert. Der Bezug war ohne Registry-Anmeldung möglich. Der vorherige Stand [v2.0.0a60](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a60) bleibt separat verfügbar. Verwende für ältere Versionen die Anleitung am jeweiligen Tag.

Das annotierte Gitea-Tag `v2.0.0a61` bezeichnet den Commit `ff288717cd531bec0dc2c79e90e092b5cbf00639`. Die Hauptzweigprüfung 1867 und die Tag-Prüfung 1868 einschließlich Release-Gate bestanden. Das [öffentliche Tag](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/v2.0.0a61) bezeichnet die bereinigte Revision [`fdb74e592f6d94f9d300d54e5724656d3ddbf56c`](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/fdb74e592f6d94f9d300d54e5724656d3ddbf56c). Gitea-Tagobjekt `24257865d036457c027b2525372f018afa357213`, Release-ID `68`. GitHub-Tagobjekt `b93507abbbf7d1dee613320396b82bd33f9fd4e8`, Release-ID `493762799`. Die interne Registry enthält das Image zum privaten Quellstand mit dem eigenen Digest `sha256:717912534344fde6918bba6b635ca599b7a0d446b26629818971809a5af1136f`. Für beide Downloads gilt der öffentliche Digest im signierten Manifest. Beide Releases liefern dieselben 13 Dateien. Die [Release Notes](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61) enthalten die Einzelprüfsummen.

Der [Installer](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a61/samuel-install.sh) hat die SHA-256-Prüfsumme `7b53a14a549ebe5dae3972f92fa4236992a3b4ec6fc293a352a84e5bdab49b46`. Das signierte [Manifest](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a61/release-manifest.json) bindet das Image an den Digest `sha256:abfe11bd3f8885bf47583860ffcbedbf16a2956738298d63e279e9eb55f584fb`. SHA-256 des Manifests `8b1a1571e3f1ee6f694988c8ec46cf2b1e300b372f57e7321a60c3b1d5895b50` und des [Offline-Handbuchs](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a61/SAMUEL-Handbuch-v2.0.0a61.zip) `528d898266456b6f834f3f4bbb7a59603997c21f7529c5f21cc655d3235ffbe4`.

Die Probe umfasste ein neues Administratorkonto, den lokalen Dashboard-Zugang per SSH-Tunnel, ein isoliertes Gitea-Projekt und die manuelle Dateibrücke. Bei laufender Arbeit (`status:wip`) blieb der Wechsel zurück zur Einrichtung gesperrt (HTTP 409). Die Auditprüfung bestätigte 38 Einträge der signierten Kette. Nach dem Container-Neustart funktionierten Anmeldung und automatische Aktualisierung. Die Statusansicht zeigt die Produktversion. Die vollständige Revision lässt sich mit `samuel doctor` prüfen.

Ein gesunder Dienst kann an ein Projekt mit fehlendem Branchschutz angebunden sein. Im Testprojekt meldete `samuel doctor` ohne Regel einen Fehler. Nach dem Einrichten der Regel für `main` bestätigte der Befehl die Sperre von Direkt- und Force-Pushes sowie die Pflichtprüfung. Die Warnung zum fehlenden PR-Prüfjob des leeren Projekts blieb bestehen. Prüfe deshalb zusätzlich das Ergebnis des erforderlichen Jobs am konkreten PR.

Bei den lokalen Startproben fehlten zunächst die Verbindung zum isolierten Gitea-Projekt und der Konfigurationseintrag für die voreingestellte Modellroute. Nach Korrektur der Testumgebung startete dasselbe Image. Die erste Vorabinstallation auf einer CPU-emulierten VM überschritt die Wartezeit des Prüfprogramms von 740 Sekunden. Der erneute Versuch auf einem frischen Host mit größerem Zeitfenster und zeitlich getrennter Systemwartung gelang. Der Einfluss der gleichzeitig laufenden Wartung ist ungeklärt.

Der Nachweis gilt für die Neuinstallation. Modellantworten, Updates bestehender Installationen und ein vollständiger Lauf vom Issue bis zum Merge mit diesem öffentlichen Digest bleiben offen. Die Golden-D0-Qualifikation steht aus.

**Installationsnachweis für v2.0.0a60**

Das annotierte Gitea-Tag `v2.0.0a60` hat das Tagobjekt `4a3342728852d5d428b7e04a72878425e625c0aa` und bezeichnet den integrierten Commit `c65d567aab14c92c928bd576d02822f3489209cf`. Die Hauptzweigprüfung 1858 und die Tag-Prüfung 1859 einschließlich Release-Gate bestanden. Das GitHub-Tagobjekt `b9788493c75c9bb3373c0dcd5ebc65f91e1333f2` bezeichnet den [öffentlichen Quellstand](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/8dd4354cf6dcd9913f53ad4f8e9e720c953cfb79). Gitea-Release-ID `67` und GitHub-Release-ID `491677086`.

Die 13 Downloads beider Releases sind bytegleich. Die [Release Notes](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a60) enthalten alle Einzelprüfsummen. SHA-256 des [Manifests](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a60/release-manifest.json) ist `8e9c705d7f7c22153a445c420dfd5106a7adfe46a28c0d46c1edb2de795b28cb`, des Installers `2268ba1896132f6c943cc6a92ea4854c3280e83f7dce7ef9e5ba67c5767f7fd1` und des [Handbuchs](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a60/SAMUEL-Handbuch-v2.0.0a60.zip) `9efb50471fa909cc6bdf5462c712de597a7bbb6efedc006772c98b11de287b61`.

Das signierte [Manifest](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a60/release-manifest.json) bindet das öffentliche Image an den Digest `sha256:360ef6921f8bc25bc0d88549405534e7ce0441f8159fc24fc73c6da06890e9b2`. Die Neuinstallation über GitHub und der Abruf ohne Registry-Anmeldung wurden auf Ubuntu 24.04.5 mit Docker 29.8.2 und Compose 5.6.0 geprüft. Die vollständige Golden-D0-Qualifikation steht aus. Es gibt noch keinen für In-place-Updates freigegebenen Referenzstand.

Die externe Probe verwendete den lokalen Zugang über einen SSH-Tunnel, ein neues Administratorkonto, ein isoliertes Gitea-Projekt und die manuelle Dateibrücke. Der erste Betriebsstart gelang mit einem offenen Issue mit `status:wip`. Der Wechsel zurück zur Administration war daraufhin gesperrt (HTTP 409). Issue und Projektcommit blieben unverändert. Die Prüfung bestätigte 40 Einträge der signierten Auditkette. Das belegt die Integrität der geprüften Einträge. Vollständigkeit, externe Modellantworten und ein durchgängiger Lauf vom Issue bis zum Merge mit diesem öffentlichen Digest bleiben offen.

Bei der Vorabprobe unter CPU-Emulation liefen Docker-Prüfungen zeitweise ins Zeitlimit. Eine Statusabfrage lieferte HTTP 503. Der Dienst erholte sich ohne Eingriff. Nach einem späteren Container-Neustart funktionierten Anmeldung und automatische Aktualisierung. Eine eindeutige Ursache des HTTP-Fehlers ist nicht belegt. Bei der öffentlichen Probe liefen keine zeitgesteuerten Ubuntu-Paketprüfungen parallel.

**Frühere Alpha-Nachweise**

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
Rückwärts- oder Abwärtskompatibilitätspflicht.
Jede Alpha darf eine Neuinstallation voraussetzen. Das gilt für CLI und API,
Konfiguration, gespeicherte Daten, Migrationen und Legacy-Pfade. Alte
Produktversionen oder Tests allein begründen keine Pflicht, frühere Formate
weiter zu lesen, einen Fallback zu pflegen oder einen Upgradepfad abzunehmen.
Bei der Festlegung der ersten unterstützten Ausgangsversion ist der Erhalt von
Konfiguration und Betriebsdaten ausdrücklich zu berücksichtigen.

Ob ein älterer Anwendungsfall noch unterstützt wird, richtet sich nach der
aktuellen Produktzusage. Eine frühere Abnahme gilt nur für den damaligen Stand.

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
