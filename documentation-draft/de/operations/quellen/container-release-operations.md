# Container-Release-Betrieb

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Einrichten und betreiben](../index.md) → [Betriebsreferenzen](index.md) → **Container-Release-Betrieb**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: e8fd06c2ddec60c2c1ed3162c42124e11a359f54 -->
<!-- Originaldatei: docs/CONTAINER_RELEASE_OPERATIONS.md -->

Fachauszug aus `docs/CONTAINER_RELEASE_OPERATIONS.md`.

Ein Betreiber, der eine vorhandene Installation aktualisieren möchte, beginnt mit der [Anleitung zum Versionswechsel](../maintenance.md). In dieser Referenz lässt sich bei einem konkreten Release nachvollziehen, welche Dateien zusammengehören, welche Sicherungen der Übergang voraussetzt und wann eine Hostaktion wirksam wird.

<!-- Anfang Originaltext -->

Das annotierte Gitea-Tag `v2.0.0a59` mit Tagobjekt `ee1d53f1df666ea1435bd243e933ec584dafeb6b` bezeichnet `468aeb89c93436c064d762642edbe0dd2e59c666`. Die Main-CI #1836 und die Tag-CI #1837 einschließlich Releaseprüfung bestanden. Gitea-Release-ID `66`, GitHub-Release-ID `481671365`. Der [öffentliche Quellstand](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/6845bb822d220ecaf13a81ac59bdadb766323d00) trägt das Tagobjekt `53358e2072801f4a72018ae4c08bc23f40cee2ad`.

Die beiden Releases liefern dieselben 13 Dateien aus. Der erneute Download bestätigte die SHA-256-Werte. Die Prüfsumme des [Manifests mit Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a59/release-manifest.json) ist `1ce3e9eb6d408f95488c0b68568d8aa72495b7ee3048fcdbffaf5119f3ae373f`, die des Installers `b95d376d3962b8a164169e2f4d8d9f287b1a687c9f18e45e8bcda08d8095564e`. Der anonyme Abruf des Images bestätigte `sha256:70e393dac7db918b65cc6f19bf0efae3eabb7ab9f10f56a8d242fec756e099be`.

Der erste Betriebsstart von v2.0.0a59 gelang im Test trotz eines vorhandenen Issues mit `status:wip`. Das Dashboard meldete den erfolgreichen Abschluss. Der Wechsel zurück zur Administration blieb bei diesem Issue gesperrt. Alle sechs Test-Issues blieben unverändert. Die Prüfung verwendete ein isoliertes Gitea und einen lokalen Modelltestdienst. Die persönliche Betreiberabnahme, ein produktiver Modellauftrag und die vollständige Golden-D0-Qualifikation nach #658 stehen aus.

Der öffentliche Release [v2.0.0a56](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a56) enthält den Quellstand `b1204cd988c60dc7c5878efd674fd7da626a7e23`. Die Rücklesung nach dem Download bestätigte den Installer, das Image und den Produktionsstart. Der verwaltete Containerweg ist für Neuinstallationen freigegeben. Für bestehende a52-Installationen ist kein In-place-Update qualifiziert.

Der native Commit `aa526af4ca18302bc9ce84e5488efaf96127b756` trägt das annotierte Tagobjekt `83f64c374f05cebc051f5d1c4e87080cde53c08e`. Der öffentliche Quellstand `b1204cd988c60dc7c5878efd674fd7da626a7e23` trägt das Tagobjekt `46e49e32e391586244641e9bb0bce6660706ddee`. Die Tag-CI 1813 bestand einschließlich Release-Gate. GitHub-Release-ID `473318679`, Gitea-Release-ID `63`. Das Manifest hat SHA-256 `c6c5ef9cd84b091af10882d387b35c2ac04cfe0d204d531c5797cf016bb12f5f`. [Release und Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a56/release-manifest.json)

Der öffentliche Release [v2.0.0a54](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a54) enthält den Quellstand `f092d7894bd40fee3375747cd203738457930b8c`. Die Rücklesung nach dem Download bestätigte den Installer, das Image und den Produktionsstart. Zwei Kundenaufträge bestanden die fachliche Prüfung am Mergecommit. Die Begründung gesperrter Aufträge war in allen regulären Ansichten gekürzt. Für bestehende a52-Installationen ist kein In-place-Update qualifiziert.

Der native Commit `f1cfce366aaea48a977bd387d87fbb170ba883fd` trägt das annotierte Tagobjekt `887fd3c8d7a3b62f37ea73f2ee3a77968a9fc797`. Der öffentliche Quellstand `f092d7894bd40fee3375747cd203738457930b8c` trägt das Tagobjekt `2a26508ed7fe1eb1e6fc80f885fec42f96c455e0`. Die Tag-CI 1804 bestand einschließlich Release-Gate. GitHub-Release-ID `473090794`, Gitea-Release-ID `61`. Das Manifest hat SHA-256 `b5423ed9abf8586f6ad189048a3974f4426cb96d19bfb5dcf89d9e1a82549e8b`. [Release und Einzelprüfsummen](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a54/release-manifest.json)

## Release für eine neue Testinstallation

Bei der Docker-Erstinstallation wählst du den Dashboard-Zugang und richtest dein Administratorkonto ein. Die Voreinstellung ist lokal. Sobald der Installer den Hintergrundstart bestätigt, darfst du sein Terminal schließen. Ein SSH-Tunnel für den Browser bleibt geöffnet. Unter **Einrichtung** wählst du Repository, optional den Branch und die Anbieterzugänge. Weitere Konten sind optional. Wähle **Prüfen und starten** und prüfe im Dashboard, ob der Betriebsstart abgeschlossen ist. [Release auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61)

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

Für künftige öffentliche Releases vor der Freigabe den fertigen OCI-Kandidaten einschließlich aller Schichten, Image-Konfiguration und Build-Historie auf Secrets prüfen. Befunde klären und das Ergebnis an den Image-Digest binden. Nach Veröffentlichung den Digest anonym aus der Registry zurücklesen. README, Installationsanleitung, Dokumentationsentwurf und öffentliche Statusübersichten mit dem Release abgleichen.

### Prüfung der Docker-Erstinstallation

Den Release-Kandidaten auf einem frischen Dockerhost installieren. Der Dialog bietet den Kontonamen `admin` an und erklärt die Passwortregeln vor der Eingabe. Bei leerem Host legt der Installer das persönliche Konto direkt an und protokolliert die Erstinstallation. Im Dashboard ein Testrepository und den Modellzugang einrichten. Nach **Prüfen und starten** die ausgecheckte Revision sowie Anmeldung und Betriebszustand prüfen.

Einen belegten Hostport simulieren, einen anderen wählen und bestätigen, dass die angezeigte Adresse diesen Port verwendet. Der Installer akzeptiert auch `--port HOSTPORT`. Ein ungültiges oder abweichend wiederholtes Passwort muss noch im selben Terminal korrigierbar sein. Nach einer unterbrochenen Aufnahme denselben Installer erneut ausführen: Release und vorhandenen Zustand prüfen, ein bereits angelegtes Konto und sein Passwort erhalten, das Setup fortsetzen. Bei fremdem oder unklarem Zustand mit Diagnose anhalten. Im root-lesbaren Protokoll unter dem beim Start angezeigten Pfad stehen Phasen und Ergebnis. Eingaben und Zugangsdaten gehören nicht ins Protokoll.

Am Ende den Login von einem zweiten Rechner prüfen. Bei der lokalen Vorgabe bleibt der Hostport an `127.0.0.1` gebunden und der Arbeitsplatz nutzt den ausgegebenen SSH-Tunnel. Beim Installer mit Zugangswahl zusätzlich direkte HTTP-Freigabe in einem isolierten Netz und HTTPS über einen vorhandenen Proxy getrennt prüfen. Für jeden Weg die Bindung vor und nach dem Betriebsstart mit der Docker-Veröffentlichung vergleichen, andere Adressen gegenprüfen und den Neustart nachweisen. Für die Übergabe die Standardzweige von Gitea und GitHub frisch abrufen. Den Produktcode mit dem freigegebenen Release vergleichen. Von beiden Startseiten aus README, Installationsanleitung, Handbuchentwurf und Wiki öffnen und den verlinkten Installer mit der Prüfsumme des Releases abgleichen. Auch den veröffentlichten Produkthinweis und den Handbuch-Download prüfen.

## #1090 Beta-Lifecycle-Auftrag

Die folgenden Kriterien dokumentieren den damaligen internen Auftrag #1090. Für eine neue Installation gilt die [Installationsanleitung](../../getting-started/install.md#öffentliche-alpha-auf-einem-docker-host-installieren).

Eine Installation bindet genau eine Codebasis. Privilegierte Hostaktionen führt der Betreiber mit dem geprüften lokalen Bootstrap aus. Dashboard und Laufzeit erhalten keinen Docker-Socket.

### Deklarierter OCI-Updatevertrag (AP 4)

Der vorhandene Manifest-Publisher ergänzt bei neu gebauten Nachfolgern von
a34 ein `update_contract`-Objekt. Bestehende veröffentlichte Manifeste bleiben
unverändert. Die Deklaration `oci-update.v1` nennt unterstützte Quellversionen
explizit, Quell-/Ziel-State-Schema 10, unveränderte
Runtime-UID/GID und `project-binding.v2`. Konfiguration, Credentials, lokale
Identität, Authority/Freigaben, Evidence, Workspaces und Projektbindung müssen
erhalten bleiben. Für diesen Schema-10-Pfad ist `migration=none`; ein anderes
Schema benötigt einen eigenen geprüften Migrationsvertrag. Ein Codewechsel
an State- oder Projektbindingschema blockiert die Manifestergänzung, bis der
Vertrag ausdrücklich angepasst wurde.

Die reine Prüfung im bestehenden Releasemodul lehnt fehlende/abgeschwächte
Verträge, unbekannte Quellversionen, Downgrades, abweichende Schemas und freie
Migrations-/Befehlsfelder ab. `declared_compatible` bedeutet ausschließlich,
dass die vorgelegten Daten diesen Vertrag erfüllen. Authentisierter
Manifestbezug, tatsächliche Host-/Konfigurationsprüfung, Backup und ausdrückliche
Operatorfreigabe bleiben separate Pflichtprüfungen. Der Rückgabewert weist
Hostchecks als `not_verified` und Qualification als `not_evaluated` aus.

Die früheren Kandidaten deklarierten `2.0.0a34` als Quelle. Nach a38
erzeugt der Publisher zunächst eine leere Liste `source_versions`.
Installation eines frischen Releases bleibt möglich. Das Dashboard und der
Operatorpfad weisen Updates auf ein solches Ziel bei der gemeinsamen
Kompatibilitätsprüfung ab. Für ein späteres Ziel ist die konkrete, geprüfte
Quellversion ausdrücklich in dessen Vertrag einzutragen.

Die Deklaration allein ist weder eine erfolgreiche reale a34-Migration noch die
Berechtigung, mit dem bisherigen Erstinstaller ein Update auszuführen. Die
implementierte Dashboard-/Operator-/Recoverykopplung führt die nachfolgend
beschriebenen Prüfungen aus; ihre tatsächlichen Nachweise bleiben commit- und
subjectgebunden im Produktstatus erhalten. Neue freigegebene Quellversionen müssen im
bestehenden Releasevertrag gezielt ergänzt und qualifiziert werden; kein
Versionsbereich oder alleiniger gleicher Schemanummernwert erteilt pauschale
Updatefreigabe. Kein neuer Publisher, Server oder Migrationsdienst.

Die gemeinsame Updatevorbereitung im vorhandenen Releasemodul verwendet die
gebundene Quelle, eine ausdrücklich gewählte kanonische Zielversion und den
bestehenden TUF-/Artefaktbezug. Ein signiertes Manifest mit einer anderen Version
wird ebenso abgewiesen wie ein fehlender oder inkompatibler Updatevertrag.
Die Rückgabe bindet Quelldokument und Zielmanifest per SHA-256 und benennt die
zu sichernden Datenklassen einschließlich SQLite-Onlinebackup, Authority-Witness,
Identität, Projekt-/Toolchainbindung und bisherigem Installer. Sie entpackt,
installiert, migriert oder startet nichts und erteilt keine Freigabe.

Der vorhandene Containerhelper kann anschließend mit `prepare_update_installer`
das Zielkit für den Operator vorbereiten. Er wiederholt zuerst die gemeinsame
Prüfung mit festem root-Owner der privaten Quelle und eigenem Cache. Erst danach
verwendet er dieselbe Archiv-/Deliveryprüfung wie der Bootstrap, statt einen
zweiten Entpacker einzuführen. Die Rückgabe nennt ausschließlich gebundene
Cachepfade; bestehende Kits werden erneut geprüft und bei Abweichung weder
überschrieben noch repariert. Das ist die interne Vorbereitung des gekoppelten Operatorwegs, kein
zusätzlicher Normalbenutzerbefehl. Es gibt
weiterhin keine Aktivierung, Sicherung, Datenmigration oder Freigabe durch diese
Funktion; tatsächliche Host-/State-/Zielruntimeprüfung bleibt erforderlich.

`prepare_installed_update` koppelt diese Vorbereitung mit dem tatsächlichen,
privaten Installationsreceipt. Beide Releasekits werden über den vorhandenen
TUF-/Artefaktpfad und denselben Entpacker geprüft. Das Quellmanifest muss exakt
zum gespeicherten Manifesthash, Image, Version und Commit passen; das Altkit
bleibt für Dateisicherung und Recovery erforderlich. Fehlende oder nicht mehr
signiert verfügbare Altartefakte blockieren diesen Vorbereitungspfad. Ein
Dashboardcache oder mitgelieferter Hash ersetzt den Nachweis nicht.

Eine vorhandene private Releasequelle bleibt maßgeblich. Ein neueres,
ausdrücklich bereitgestelltes Bootstrap-Paket darf einen neueren Verifier binden,
aber weder Root, Bezugsadressen noch Zielauflösung der Installation ändern.
Nur für tatsächliches a34 ist ein fehlender neuer Releasequellen-Eintrag zulässig:
Die Quelle wird dann aus der expliziten Paketbindung vorläufig vorbereitet und
als noch zu übernehmen ausgewiesen. Weder Installation noch Vertrauensquelle
werden dabei geschrieben. Bei anderen Versionen ist ein fehlender Eintrag ein
Recoveryfall; beschädigte oder manipulierte Einträge werden nie ersetzt.
Änderungen von Receipt oder Quelle während des Bezugs verhindern ein vollständiges
Vorbereitungsergebnis. Erstvertrauen bleibt unabhängig offen.

Die vorgelagerte Statebeobachtung verwendet `state status --read-only --json`
mit dem vorhandenen lesenden SQLite-Adapter. Der gewöhnliche Statusaufruf kann
initialisieren oder migrieren und ist dafür ungeeignet. Schemawerte dieser
internen Vorbereitung sind tatsächlich zu beobachten; sie sind keine
Dashboardanweisung oder freigegebene Migrationsvorgabe. Reconcile-/Workflowblocker,
Zielruntimeidentität, gehaltene Wartung, Sicherung und ausdrückliche Freigabe
bleiben Pflichten des äußeren Operatoraufrufs. Dieser Teilnachweis ist noch keine
öffentliche Updateausführung oder erfolgreiche a34-Gesamtmigration.

Für die unabhängige Auswahl der bestehenden Installation liest derselbe Helper
mit `read_installation_receipt` das vorhandene `.container-install.json`.
Die gemeinsame Dateilesefunktion prüft tatsächlich geöffnete reguläre Bytes,
root-Owner/-Gruppe, private Rechte, Größenlimit und Änderungen während des Lesens.
Das Receipt muss exakt dem bekannten Einzelprojektlayout unter dem ausdrücklich
gewählten Hostpräfix entsprechen. Version, Revision, Imagedigest, Manifesthash,
Port, Projektname und nicht privilegierte Runtime-UID/GID werden validiert;
zusätzliche Felder oder fremde Pfadklassen sind unzulässig. Die Rückgabe enthält
den Hash genau dieser Bytes. Sie allein bestätigt weder einen laufenden Container
noch den Manifestinhalt oder vorhandene Mounts; die bestehenden unabhängigen
Release-/Layout-/Zustandsprüfungen bleiben vor Hostaktionen erforderlich.
Der Leser schreibt, repariert und initialisiert nichts und stellt noch keinen
öffentlichen Updateaufruf bereit.

Die Dashboardanbindung zeigt diese Vorbereitung mit getrennten lokalen und
ausdrücklich abgefragten SCM-Blockern. Die passive Ansicht lädt keine Releases;
parallele Vorbereitung wird abgewiesen, geänderte Installations-/Quellenbindungen
werden sichtbar veraltet. Sie schreibt keine Konfiguration oder Freigabe.
Eine aktuelle Vorbereitung ohne bekannte Blocker zeigt den notwendigen lokalen
Operatoraufruf. Er wird im unabhängig geprüften Bootstrap-Paket mit denselben
Hostrechten und gegebenenfalls demselben `--root` ausgeführt. Die Oberfläche
führt ihn nicht aus. Der Operator muss die gemeinsame Prüfung mit
der geschützten eigenen Quelle, eigenem Cache und erneut
beobachtetem Installationszustand ausführen. Manipulierte Dashboardangaben zu
Freigabe, Hostchecks oder Erstvertrauen werden dadurch nicht übernommen. Auch
erfolgreiche Vorbereitung bedeutet nur deklarierte Kompatibilität; tatsächliche
Host-/Zielruntimeprüfungen, Backup, Betreiberfreigabe, Recovery und Erstvertrauen
bleiben gesondert nachzuweisen.

Die Deklaration grenzt mechanische Releasebindungen mit `release_rebinding`
ausdrücklich ein: Installations-Releaseidentität, Installationshash der gleichen
Projektbindung und erneut geprüfte Releaseidentität der Verifier-Toolchain.
Keine Workflowfreigabe oder fachliche Policy darf dadurch übertragen oder
umgeschrieben werden. Bestehende Freigaben/Evidence bleiben an ihren bisherigen
Subject gebunden; die neue Toolchain erhält einen neuen Gate-Policy-Digest und
benötigt neue Ausführungsnachweise. Aktive oder fortsetzbar wartende Vorgänge
bleiben durch die bestehende Wartungszulassung blockierend.

Die vorbereitenden Funktionen im bestehenden Projekt-/Toolchainmodul verändern
keine aktive Registrierung. Projektpfad, Repoidentität, initiale Revision,
Quell-Dateisystemidentität, UID/GID und alle Installationspfade bleiben gleich;
nur der Hash des geprüften neuen Installationsreceipts wird vorbereitet. Ein
inzwischen fortgeschrittener Checkout wird nicht auf den initialen SHA
zurückgesetzt. Der Operator muss den tatsächlichen Hostzustand zusätzlich prüfen.

Bei einer registrierten Python-Toolchain werden bestehende Lock-, Paket- und
Distributionsbytes sowie die bisherige Release-/Imagebindung geprüft. Nur bei
identischer Python-/Plattformidentität wird eine getrennte neue Kopie vorbereitet,
mit neuem Release-/Imagedigest gebunden und durch den unveränderten Runtime-
Validator erneut geprüft. Keine Paketauflösung, kein Download, keine Candidate-
Hooks und keine Änderung des alten Toolchainbaums. Andere Python-/Plattformstände,
Drift, Pfadüberlappung oder Teilfehler blockieren; ein Teilverzeichnis ist kein
fertiges Ergebnis. Tatsächliche Target-Runner-/Readinessprüfung, gebundene
Aktivierung, Backup und Recovery bleiben Aufgabe der anschließenden Installer-
Anbindung. Diese Funktionen sind noch kein ausführbarer Updateaufruf.

### GitHub-Einstieg für eine öffentliche Alpha vorbereiten

Der geprüfte öffentliche Schema-2-Dateisatz bindet das öffentliche Image unter
`ghcr.io/alexander-benesch/samuel@sha256:…`. Die TUF-Metadaten und Targets
werden als Dateien des versionierten GitHub-Prereleases ausgeliefert. Das
Manifest hat den Targetnamen `release-manifest.json`. Die Dateinamen im
Release müssen dem gewählten TUF-Modus für Versions- und Hashpräfixe entsprechen.

Im Release-Verzeichnis den Einstieg aus dem Manifest, dem danebenliegenden
OCI-Kit und der für dieses öffentliche Release bestimmten, signierten
TUF-Root erzeugen:

```bash
python /pfad/zum/checkout/tools/github_bootstrap.py release-manifest.json trusted-root.json samuel-install.sh
```

Der Generator bindet Installer und Helper aus dem geprüften Kit, die öffentlichen
Root-Metadaten, das Image und den HTTPS-Pfad für genau dieses Tag. Private
Signierschlüssel verbleiben beim Publisher. Vor der Freigabe eine frische
Installation und den Abbruch bei veränderten Downloads prüfen. Die öffentliche
Abnahme verwendet anschließend den README-Befehl und einen anonymen Imagepull.

### Bootstrap-Vertrauen und relevante Transportgrenzen

| Grenze / beobachteter Stand | Verbindliche Behandlung |
|---|---|
| Nativer Gitea-Bezug | Am 13.11.2026 antwortete der konfigurierte interne Endpunkt über HTTP; TLS am selben Host/Port scheiterte. Konkrete private Adresse bleibt Betreiberkonfiguration. Andere TLS-Zugänge und durchgängiges HTTPS sind nicht nachgewiesen. |
| Publisher/Registry | Vorhandene Owner-/Token-Scope-, Manifest- und Digestprüfungen erhalten. `--registry-insecure` ist eine explizite interne Transportausnahme, kein Erstvertrauensnachweis; Authentisierung allein schützt keine unverschlüsselte Übertragung. |
| Setup-/Production-Dashboard | Loopback mit SSH-Tunnel ist die Vorgabe. Nur bei ausdrücklicher Wahl im neuen Installer wird eine einzelne Host-IP veröffentlicht. Das betrifft auch API und Webhooks. Docker vor 28 kann Loopback im gleichen Layer-2-Netz erreichbar machen. Bei IP-Weiterleitung können fremde Netze die gewählte Adresse erreichen. Die Netzgrenzen sind am Ziel zu prüfen. HTTP im internen Containerpfad und lokale Identity-/API-Prüfungen ergeben keine HTTPS-Zusage. Eine benötigte Tunnel-/Zugriffseinrichtung gehört sichtbar zum konkreten Benutzerweg. |
| SCM-/Providerzugänge | Bereits konfigurierte HTTP-/HTTPS-Ziele getrennt prüfen und in der laufbezogenen Evidence ohne Secrets erfassen. Ein funktionierender Zugang qualifiziert keinen anderen Transport. |

**Phase 1 – interne Alpha-/Beta-Qualifikation:** Ein versioniertes Bootstrap-Paket
mit gebundener initialer TUF-Root darf nur über einen ausdrücklich bestimmten,
authentisierten und unabhängig verifizierten Übergabeweg benutzt werden. Vor
seiner ersten Ausführung das gesamte Paket gegen die unabhängig authentisierte
Bindung prüfen; ein mitgelieferter Hash aus derselben ungeprüften Quelle genügt
nicht. Für diese interne Übergabe blieben Übergabeweg und Root **OFFEN / NOT_VERIFIED**. Der Nachweis
bindet Betreiberentscheidung, Paketversion/-Digest, Root-Version/-Digest und
Schlüssel-/Schwellwertkonfiguration sowie die Zielhostprüfung. Keine privaten
Schlüssel oder Zugangsdaten in Evidence. Die TUF-Root wird nicht erst aus einem
unverifizierten Bootstrap als vertrauenswürdig übernommen.

**Öffentliche Erstinstallation.** Installer und signierte Metadaten findest du im [Release v2.0.0a61](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61).

**Planungsstand vom 19.11.2026.** GitHub war die vom Betreiber am 19.11.2026
bestimmte Plattform. Das Folgevorhaben #1140 führt den konkreten HTTPS-Bezug
für Erstinstallation und Updates, den vertrauenswürdigen Bootstrap, die
initiale TUF-Root und die automatische Updateprüfung. URL, Vertrauensbindung
und Zielhostablauf benötigen eine eigene Qualifikation. Die unabhängige
interne Erstübergabe bleibt technisch NOT_VERIFIED. Der Betreiber hat sie am
selben Tag aus den Abschlusskriterien von #1090 genommen.

### TUF-Artefaktbezug im vorhandenen Release-CLI

`samuel-release fetch` verwendet `python-tuf` für Root-Rotation,
Signaturschwellwerte, Ablaufzeiten, Metadatenversionen und Target-Prüfung.
Die vorhandenen Installer-/Manifest-/Imageprüfungen bleiben anschließend
erforderlich. Ein signiertes Artefakt ist noch kein kompatibles oder zur
Aktivierung freigegebenes Release.

Für die interne technische Qualifikation sind alle Eingaben ausdrücklich
bereitzustellen: `--trust-root FILE`, `--trust-root-sha256 SHA256`,
`--metadata-url URL`, `--targets-url URL`, `--cache-dir DIR` und `--target PATH`.
Es gibt keine voreingestellte Downloadadresse oder Root. Die Root-Datei muss
außerhalb des schreibbaren Cache liegen; ihre Bytes werden vor jedem Bezug
gegen die unabhängig bereitgestellte SHA-256-Bindung geprüft. Ein Hash aus
demselben ungeprüften Paket ist kein unabhängiger Nachweis. Die tatsächliche
authentisierte Übergabe des ausgeführten Bootstrap-Codes **und** der Root bleibt
der oben beschriebene offene Erstvertrauensnachweis. Auch ein erfolgreicher
Bezug meldet deshalb `initial_handoff: not_qualified_by_this_check`.

Mit `--release` bezeichnet `--target` das Release-Manifest. Der Befehl prüft
Manifestidentität, Schema und die vollständige Artefaktliste und bezieht dann
alle Einträge über denselben TUF-Vertrag. Die Targets liegen im selben
signierten Verzeichnis wie das Manifest; die Manifestnamen sind einfache,
eindeutige Dateinamen, keine URLs oder Hostpfade. Jedes Artefakt muss sowohl
seine TUF-Bindung als auch Länge und SHA-256 im Manifest erfüllen. Der bestehende
Manifestprüfer der nativen Releasehilfe wird dafür wiederverwendet. Erst nach
vollständigem Erfolg enthält die JSON-Ausgabe Manifest- und Artefaktreceipts
sowie Version und Revision. Bei einem Fehler gibt es kein vollständiges
Ergebnis; bereits verifizierte Cachedateien bleiben erhalten. Auch dieses
Ergebnis autorisiert weder Entpacken noch Installation oder Aktivierung und
qualifiziert keine Erstübergabe. Der spätere Bootstrap kann diesen Baustein
verwenden; die technischen Flags sind keine zusätzlichen Normalbenutzerschritte.

Der Cache ist ein privates Operatorverzeichnis mit Modus `0700`, getrennt von
Runtime-State und Konfiguration. Dieselben Cachepfade bei Folgebezügen
weiterverwenden: Die gespeicherten signierten Metadaten enthalten den Stand
für die Rollbackprüfung. Einen beschädigten Cache nicht still löschen und
neu initialisieren. Eine lokale Prozesssperre verhindert parallele Bezüge;
ein abgebrochener Download ersetzt kein zuvor verifiziertes Artefakt. Die
Bibliothek prüft Ablaufzeiten gegen die Uhr des ausführenden Hosts.

HTTP und HTTPS sind ausdrücklich konfigurierbare Transportwege. TUF prüft
die signierten Inhalte; der Befehl bestätigt weder TLS noch eine vertrauliche
Übertragung. Zugangsdaten in URLs, Queryparameter, Fragmente, lokale Datei-URLs,
Traversal und Root-Symlinks werden abgewiesen. Ein privater Distributionsweg
mit zusätzlicher Transportauthentisierung ist dadurch noch nicht integriert
oder qualifiziert. Kein neuer Server oder TLS-Aufbau ist Bestandteil dieses
Teilpakets.

Die JSON-Ausgabe nennt verifizierten Targetpfad, lokalen Artefaktpfad, Länge,
SHA-256 und Root-Bindung. Artefakte werden unter ihrem unveränderten Dateinamen
in einem Hashverzeichnis abgelegt. Kein Entpacken, Docker-Aufruf, Dienstwechsel,
Runtimebootstrap, Update oder Workflowstart folgt daraus. Die bestehenden
lokalen `init`-/`stage`-/`verify`-/`activate`-Funktionen laden den TUF-Client
nicht und bleiben bei einem fehlenden Trust-Client aufrufbar. Dieser technische
Bezugsbefehl ist kein zusätzlicher manueller Schritt des geplanten normalen
Ein-Aufruf-Installationswegs; der vorhandene Installer ruft ihn intern über
das nachfolgend beschriebene Profil auf.

Das Bootstrap-Profil ist ein **Distributionsinput**, keine neue Runtime-
Konfiguration oder Freigabequelle. Es wird zusammen mit dem versionierten
Installer/Helper und der benachbarten `trusted-root.json` über den ausdrücklich
festzulegenden Übergabeweg bereitgestellt. Seine strikte JSON-Oberfläche ist:

| Feld | Bindung |
|---|---|
| `schema_version` | Ganzzahl `1` |
| `bootstrap_image` | Unveränderliche Produktimagereferenz `…@sha256:…` mit integriertem Release-/TUF-Bezug; keine neue Imageart |
| `trust_root_sha256` | Unabhängig verifizierte SHA-256-Bindung der initialen Root |
| `metadata_url`, `targets_url` | Explizite Transportendpunkte nach dem oben genannten Vertrag |
| `manifest_target` | Sicherer relativer Targetpfad des gewünschten Release-Manifests |
| `manifest_target_template` (optional) | Betreiberseitig bestimmter relativer Targetpfad mit genau einem `{version}` für spätere Versionsauswahl; keine URL, kein Shelltemplate. Ohne dieses Feld bleibt die Installation möglich, die Versionsauflösung für Updatevorbereitung ausdrücklich unkonfiguriert. |

Es gibt kein ausgeliefertes Profil mit produktiven Beispielwerten. Vor der
**ersten Ausführung** müssen Paket/Code, Imagebindung und initiale Root unabhängig
authentisiert sein; das Programm kann diese Betreiberentscheidung nicht selbst
beweisen. Das Profil darf keine Shellbefehle, Mounts oder Composeaufträge
enthalten. Der Prüflauf hat nur lesende Bootstrapinputs und einen privaten
Cachemount. Archivpfade, Links, doppelte Dateien und fehlende Pflichtdateien
werden vor dem Entpacken abgewiesen; danach prüft der vorhandene Deliveryvertrag
alle ausgelieferten Installer-/Composebytes erneut. Erst dann führt der Host
das gebundene vorhandene Installationsprogramm aus. Es gibt keinen zusätzlichen
manuellen `fetch`-, Prüfsummen- oder Entpackschritt im Benutzerweg.

Der äußere Installer-Cache bleibt privat (`0700`). Das veröffentlichte Kit
innerhalb dieser Grenze erhält ausdrücklich lesbare Verzeichnisse (`0755`)
und Dateien (`0644`), unabhängig von der privaten Operator-umask. Nur dieses Kit
wird für die Deliveryprüfung read-only eingebunden; der Prüfer bleibt beim
nicht privilegierten Imagebenutzer. Bestehende abweichende Kitrechte führen
zum Abbruch statt zu einer stillen Rechtekorrektur.

Der Bootstrap erhält das validierte Profil und die ursprünglichen öffentlichen
Root-Metadaten als inhaltsgebundenen Quelldatensatz im vorhandenen privaten
Cache. Der bestehende Initialisierungshelper legt bei der Erstinstallation
eine Operatorquelle `/etc/samuel/.release-source.json` (root, `0600`) und eine
separate Runtimeprojektion `config/release-source.json` (Runtime-Owner, `0600`)
an. Bei `--root` gelten dieselben Prefixpfade. Die Projektion ist Dateninput
für spätere Dashboardvorbereitung, keine Hostauthority. Privilegierte Aktionen
müssen die getrennte Operatorquelle unabhängig lesen und prüfen; eine veränderte
Runtimekopie darf sie nicht ersetzen. Das verlangt keinen weiteren Benutzeraufruf. Der bestehende
Quellenleser kann Eigentümer und private Dateirechte am tatsächlich geöffneten
Dateideskriptor erzwingen; die privilegierte Wiederprüfung muss dafür fest
`source_owner=(0, 0)` an die gemeinsame Updatevorbereitung übergeben. Das ist
kein Dashboardparameter. Eine falsche Ownership oder Gruppen-/Fremdrechte
stoppen vor dem Releasebezug. Änderungen während des Lesens werden ebenfalls
abgewiesen. Dieser Teilnachweis ersetzt weder den unabhängigen Abgleich mit der
Installation noch die Host-/Stateprüfung, Freigabe oder Erstvertrauensqualifikation.
Die Dashboardansicht verwendet weiterhin ihre unverbindliche Runtimeprojektion.

Eine andere bestehende Quelle wird nicht überschrieben. Bei erneuter
Initialisierungsprüfung werden vorhandene Daten einschließlich Ownership/Rechte
nur verglichen; fehlende Quelle einer bestehenden Installation wird nicht
ungefragt nachgerüstet. Nach einem I/O-Abbruch bleiben Teilstände zur ausdrücklichen
Operatorprüfung erhalten. Das ist ein Recoveryfall, kein erfolgreicher Normalweg.
Die Quelldaten gehören zusammen mit den bisherigen Installationsbindungen in die
Operator-Sicherung. Sie enthalten keine privaten Schlüssel oder Zugangsdaten.
Ein gespeicherter Root-Digest oder eine eigene Kopie qualifiziert weiterhin
keinen Erstvertrauensweg; der Datensatz hält `initial_handoff` ausdrücklich auf
`not_qualified_by_this_check`. Kein gewählter produktiver Kanal oder Trust Root
wird ausgeliefert. Das Dashboard kann ein Update vorbereiten. Der Betreiber führt die gebundene Wartungsaktion am Host aus.

Eine erfolgreiche Vorbereitung bedeutet weiterhin kein Erstvertrauens-PASS.
Fehlender Trust-Client, falsche Profile, defekte Signaturen, fehlende Artefakte
oder manipulierte Kits blockieren vor Identityaufnahme und Runtimestart. Der
Cache wird nach Fehlern nicht still zurückgesetzt. Installationsfehler und
Recovery des gestarteten bestehenden Installers behalten ihren eigenen Vertrag.

Referenz für die wiederverwendete Bibliothek:
[python-tuf: expliziter Bootstrap-Anker](https://theupdateframework.readthedocs.io/en/stable/INSTALLATION.html)
und [Updater-Vertrag](https://theupdateframework.readthedocs.io/en/stable/api/tuf.ngclient.updater.html).
Tests mit lokal erzeugten Testschlüsseln und einem lokalen HTTP-Repository
prüfen diesen Bezugsmechanismus, keine reale Betreiber-Root oder Distribution.

## Optionales Verifier-Artefakt (#978)

Gebundene Versionsproben nutzen das effektive TEST-Budget bis höchstens 60 Sekunden. Für ungebundene Verfügbarkeitsproben gelten acht Sekunden.

Der releasegebundene OCI-Installer liefert zusätzlich den geprüften
`containers/verifier-pytest.lock` innerhalb seines bestehenden Kit-Assets. Der Imagebau lädt die Wheels mit Hashprüfung in ein separates Verzeichnis. Der verwaltete Erststart vergleicht den Lock im Image mit dem Lock im signierten Kit und installiert das Profil bei erkanntem pytest-Bedarf offline in den projektgebundenen Verifier.
Der Samuel-Runtime-Lock, die OCI-Imagebytes und der Schema-2-Releasevertrag
werden dadurch nicht um projektspezifische Testpakete erweitert. Nach
Erstinstallation bereitet `samuel-container toolchain` diese Pakete ausdrücklich
offline in einem kurzlebigen Container aus dem manifestgewählten Image vor.
Ein eigenes Toolchainmanifest bindet Paketbytes, Lock, Distributionsversionen
und Python-/Plattform-/Releaseidentität; sein SHA-256 liegt in der bestehenden
Eval-/Gate-Policy. Der rootgeführte read-only Zusatzmount und sein
Installationsreceipt sind Teil des offiziellen Installerpfads. Vorbereitung
ersetzt keine vorhandene Toolchain und verleiht keine Qualificationauthority.
Gitea und GitHub verwenden denselben Runnerpfad. Der unabhängige Test muss
auch dieses Artefakt und den getrennten Doctor-Prüfer binden; ein früherer
Release- oder D0-Nachweis gilt dadurch nicht für die neue Kombination.
Operatoraufrufe und Grenzen: [INSTALL.md](../../getting-started/quellen/install.md#oci-pythonpytest-toolchain-und-separater-doctor-prüfer-978).

## OCI-Erstinstallation durch den Betreiber (#970)

Der neue Benutzerpfad steht in [INSTALL, Abschnitt 9.1](../../getting-started/quellen/install.md#91-oci-erstinstallation-auf-einem-leeren-docker-host-970):
unabhängig geprüftes Bootstrap-Paket → ein `samuel-container install` einschließlich
Administratoraufnahme → authentisiertes Setup-Dashboard → explizites
`samuel-container start` einschließlich bestätigter Erstprojektbindung mit Config read-only.
Bezug, Manifestprüfung und gemeinsamer nichtinteraktiver Initialisierer laufen
im vorhandenen Installer; die technische Vollform für ältere Kits bleibt separat. Der Bootstrap verwendet Defaults und UID/GID aus dem tatsächlich
gebundenen Image. Die Publisherfunktion `_smoke_compose()` ist kein Ersatz
für diesen Benutzerpfad. Historische a15-Teilnachweise empfehlen keine aktuelle
Installation; maßgeblich ist der neueste gewählte Release samt Manifest.

## Produktimage wechseln: heutige Betriebsgrenze

Für die #1090-Installation das Update im Dashboard vorbereiten und genau den
angezeigten Operatoraufruf `samuel-container update --target <Release-ID>`
im aufbewahrten Bootstrap-Paket bestätigen. Die CLI prüft Release, TUF,
Versionsvertrag, Zustand und Freigabe unabhängig erneut und koppelt die
vorhandenen Sicherungs-, Metadaten- und Composeaktionen. Ein manuelles Stoppen,
Ändern des Image-Digests und `compose up` ersetzt diesen Wartungsvertrag nicht.
[Normalweg, gebundene Fortsetzung und vollständige Quellrücksicherung](../../getting-started/quellen/install.md#kontrolliertes-oci-update-und-gebundene-fortsetzung-1090).

Die unterstützten Ausgangsversionen sind eine exakte Manifestliste; weder ein
neueres Versionslabel noch ähnliche Dateien erlauben einen ungeprüften Wechsel.
Der Quellrestore verlangt passende Dateien und State, Reconcile, gegebenenfalls
lokale Identity-Recovery und einen ausdrücklichen Quellstart. Witness und Audit
werden nicht still zurückgesetzt. Es gibt keinen automatischen Fallback auf einen
älteren Tag und keine allgemeine Cross-Release-/Dateisystem-Recoveryzusage.

`/app/data`, `/samuel-workspaces`, Betreiber-
Secrets und Konfiguration bleiben außerhalb des Images; die bestehende
Preserve-/Replace-/Reject-Grenze gilt weiter. Der Produktstatus trennt die
Entwicklungsnachweise von der eigenen Abnahme veröffentlichter Artefakte.

## Konfigurationsmounts und Installationsprüfung (#1072)

Production hält die allgemeine Konfiguration read-only; ausschließlich die
beiden LLM-JSON-Dateien und `llm/prompts/` sind für die bestehende exklusive
Konfigurationssitzung schreibbar. Der Erstinstaller erstellt den Promptordner
mit Runtime-Eigentümer und privaten Rechten. Setup ersetzt die Mountliste,
damit atomare JSON-Ersetzung keine geerbten Dateimounts trifft; die getrennten
Log-/Backup-Pfade sowie danach ergänzte Projekt-/Toolchain-Overlays bleiben
bestehen. Die lokale Administratoranmeldung und die Prüfung der aktiven Version erfolgen am installierten System. Ein falscher Prozessmodus, eine abweichende Revision oder unerfüllte Startvoraussetzungen verhindern die erfolgreiche Startprüfung.

## Offizielles OCI-Installationspaket (#970/#971)

Seit v2.0.0a27 materialisiert das Release-Gate zum Wheel, sdist
und Runtime-Lock zusätzlich `samuel-oci-<Version>.tar.gz` und beide Compose-Dateien.
Alle drei Assets sind im bestehenden Release-Manifest mit Größe und SHA-256
gebunden. Das Kit ist deterministisch und enthält keine Betreiberquellen.
Der Operatorpfad ist `samuel-container install` → authentisiertes Setup →
`samuel-container start`; siehe INSTALL Abschnitt 9.1. Die Imageauthority bleibt
`container.reference`. Logs und Backups liegen am Host in getrennten Verzeichnissen. Der [Installationsablauf](../../getting-started/install.md) führt vom geprüften Kit bis zur Anmeldung.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Setup, Wartung und Versionswechsel](../maintenance.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#container-release-betrieb) |
