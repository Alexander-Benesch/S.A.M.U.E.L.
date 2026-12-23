# Installation und Erstanmeldung

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Erste Schritte](index.md) → **Installation und Erstanmeldung**
<!-- /Pfadanzeige -->

<!-- Originaldatei: docs/INSTALL.md -->
<!-- Quellenfassung: fef1e37160c7365d51234fc0d50a00b4ec6e4309 -->

<!-- Anfang Originaltext -->

Diese Anleitung gilt für eine neue Testinstallation der öffentlichen Alpha **v2.0.0a61**. Für einen Linux-Server empfehlen wir das fertige Docker-Image. Wer S.A.M.U.E.L. ohne Docker ausführen oder am Quellcode arbeiten möchte, kann dieselbe Version manuell mit Python installieren. [Release und Downloads auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61)

## Öffentliche Alpha auf einem Docker-Host installieren

**Empfohlen.** Du brauchst einen Linux/amd64-Host mit Docker Engine ab 26, dem Compose-Plugin ab 2.26, Internetzugang und `sudo`. Mit `docker version` und `docker compose version` kannst du die vorhandenen Versionen prüfen. Öffne auf dem Zielhost ein interaktives Terminal und führe in einem eigenen Verzeichnis diesen Befehl aus.

Der [GitHub-Release v2.0.0a61](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61) ist für frische Testinstallationen verfügbar. Fehlt eine Datei oder weicht eine Prüfsumme ab, brich ab. Für andere Versionen gilt die Anleitung am jeweiligen Tag.

Für den ersten Auftrag müssen nach der Installation standardmäßig mindestens **640 MiB** auf dem Workspace-Dateisystem frei sein (512 MiB Mindestplatz und 128 MiB je neuer Arbeitskopie). Aktive Reservierungen kommen hinzu. Bei knappem Platz nennen Einrichtung und Doctor den betroffenen Pfad und den benötigten freien Speicher. Auf dem Dockerhost zeigt `df -h /srv/samuel/workspaces` den freien Platz am Standardpfad.

```bash
curl --proto '=https' -fsSL https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a61/samuel-install.sh -o samuel-install.sh && sha256sum samuel-install.sh
```

Erwartete SHA-256-Prüfsumme für `samuel-install.sh` aus v2.0.0a61

`7b53a14a549ebe5dae3972f92fa4236992a3b4ec6fc293a352a84e5bdab49b46`

Vergleiche die ausgegebene SHA-256-Prüfsumme mit dem Eintrag für `samuel-install.sh` in den [Release Notes für v2.0.0a61](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61). Fehlt der Wert oder weicht er ab, brich ab. Nur bei Übereinstimmung im selben Verzeichnis starten.

```bash
sudo bash samuel-install.sh
```

Für v2.0.0a61 legt das [signierte Manifest](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a61/release-manifest.json) das öffentliche Docker-Image fest. Vergleiche bei Bedarf den Digest `sha256:abfe11bd3f8885bf47583860ffcbedbf16a2956738298d63e279e9eb55f584fb`. Die Neuinstallation wurde geprüft. Für ein In-place-Update gibt es noch keinen qualifizierten Referenzstand.

**Wann kann ich das Terminal schließen?** Warte auf die Bestätigung des Hintergrundstarts. Die Einrichtung läuft dann im Dashboard weiter. Das Terminal für einen SSH-Tunnel bleibt geöffnet. Erst die Abschlussmeldung im Dashboard bestätigt den erfolgreichen Betriebsstart.

Der Installer prüft die signierten Release-Dateien und lädt das öffentliche Image `ghcr.io/alexander-benesch/samuel:v2.0.0a61` anhand seines Digests. Dafür brauchst du weder ein GitHub-Konto noch eine Registry-Anmeldung.

### Was du im Terminal eingibst

Beim Installer mit dem S.A.M.U.E.L.-Logo beginnen Eingabeaufforderungen mit `>`. Bei `> Anmeldename [admin]:` übernimmt Enter den Namen `admin`. Die Passwortabfrage von `sudo` gehört zu Linux und kann schon vorher erscheinen.

| Anzeige | Was du eingibst und warum |
|---|---|
| `[sudo] password for …:` | Falls Linux fragt, gib dein Linux-Passwort ein, damit der Installer Docker und die Systemverzeichnisse einrichten kann. Die Eingabe bleibt unsichtbar. |
| `Auswahl [1]:` | Enter wählt den lokalen Zugang. Mit `2` wählst du HTTP im Netz und mit `3` einen HTTPS-Reverse-Proxy. Bei `[j/N]` lehnt Enter die HTTP-Freigabe ab. |
| `Anmeldename [admin]:` | Mit Enter übernimmst du `admin`. Du kannst einen eigenen Namen für die Anmeldung am Dashboard eingeben. |
| `Freier Dashboard-Hostport:` | Erscheint bei einem belegten Port. Wähle einen freien TCP-Port auf dem Dockerhost, beispielsweise `7780`. Du kannst ihn auch beim Start vorgeben, etwa mit `sudo bash samuel-install.sh --port 7780`. |
| `Neues Dashboard-Passwort:` / `Dashboard-Passwort wiederholen:` | Gib dein Dashboard-Passwort zweimal ein (12 bis 1024 Zeichen). Beim Tippen werden keine Zeichen angezeigt. Bei einem Fehler fragt der Installer erneut. |

Die Meldungen über Bootstrap, Download und Signaturprüfung verlangen keine Eingabe. Der erste Download kann mehrere Minuten dauern. Während der Wartungsprüfung kann die erste Antwort bis zu 180 Sekunden dauern. `SCM not configured` ist an dieser Stelle zu erwarten. Das Repository wird später im Dashboard eingerichtet.

Bei einer Unterbrechung denselben Installer erneut starten. Er übernimmt Anmeldenamen, Zugang und Port aus der begonnenen Einrichtung.

Bei einem Abbruch steht der genaue Pfad zum **Installationslog** in der letzten Terminalmeldung. Öffne diese Datei auf dem Dockerhost mit `sudo less /var/log/samuel-install.XXXXXXXX.log` und ersetze den Beispielpfad durch den angezeigten Pfad. Das Log enthält die Installationsphasen, den Abbruchgrund, verfügbare technische Fehlerursachen und den Exitcode. Jeder Aufruf erhält eine eigene Datei. Passwörter, Tokens und Terminaleingaben werden nicht mitgeschrieben.

### Das Setup-Dashboard öffnen

Warte auf die Ausgabe „3. Dashboard öffnen“. Verwende die angezeigte Browseradresse und den eingerichteten Anmeldenamen. Sobald der Installer den Hintergrundstart bestätigt, kannst du das Terminal schließen. Die Bestätigung gilt für die Übergabe. Das Dashboard zeigt später, ob der Betrieb erfolgreich gestartet ist. Bei einer Unterbrechung vor der Bestätigung denselben Installer erneut starten.

**Zugang wählen.** Unter **Dashboard-Zugang wählen** stehen drei Wege zur Verfügung. Du brauchst `curl` auf dem Dockerhost und für die Adressauswahl `ip` aus iproute2.

1. **Nur auf diesem Dockerhost** ist die Vorgabe. Öffne dort `http://127.0.0.1:7777` oder nutze den unten beschriebenen SSH-Tunnel.
2. **Direkt über das Netzwerk** veröffentlicht das Dashboard an einer gewählten Host-IP. Prüfe den Vorschlag oder wähle die Nummer der passenden Adresse. Erst nach deiner Bestätigung mit `j` ist HTTP über das Netzwerk erlaubt. Passwort, Sitzung, SCM- und Modellzugänge werden unverschlüsselt übertragen. Verwende diesen Zugang nur in einer abgeschirmten Testumgebung. Öffne die angezeigte HTTP-Adresse direkt am Arbeitsplatz.
3. **Vorhandener HTTPS-Reverse-Proxy** ist der empfohlene Netzwerkzugang für den Betrieb. Gib die vollständige externe Adresse ein, etwa `https://dashboard.example.org`, ohne Unterpfad. Leite am Proxy die gesamte Website einschließlich `/api/` an den angezeigten HTTP-Port weiter. Erreicht der Proxy den Dienst über Loopback, bestätige mit Enter. Bei einem getrennten Proxy wähle die Backend-IP und sichere den unverschlüsselten Abschnitt gegen fremden Zugriff. Öffne ausschließlich die HTTPS-Adresse. Der Installer aktiviert sichere Cookies. Zertifikat und Proxy stellt der Betreiber bereit.

Der Hostport ist mit `--port` wählbar. Bei einem Konflikt fragt der Installer nach einem freien Port. Die Auswahl gilt auch nach dem Wechsel in den Betrieb. Fehlt die Adresse später, stelle die gewählte Hostadresse wieder her. Der Installer wechselt nicht selbständig auf eine andere Schnittstelle. Unter **Einrichtung → Systemeinstellungen** und mit `samuel doctor` kannst du die Konfiguration nachlesen. Prüfe die Anmeldung vom vorgesehenen Arbeitsplatz und kontrolliere, dass unerlaubte Zugänge gesperrt bleiben. Die IP-Bindung ersetzt keine Firewall. Bei Docker vor 28 können selbst lokale Veröffentlichungen im selben Netz erreichbar sein.

**Nur bei lokalem Zugang auf einem entfernten Dockerhost** den folgenden Befehl auf deinem Arbeitsplatz ausführen. Ersetze `BENUTZER@HOST` durch denselben SSH-Zugang, mit dem du auf den Dockerhost kommst.

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:17777:127.0.0.1:7777 BENUTZER@HOST
```

Lass den Tunnel geöffnet und rufe auf dem Arbeitsplatz `http://127.0.0.1:17777` auf. SSH muss auf dem Dockerhost erreichbar sein und TCP-Portweiterleitung erlauben. Die bestehende Docker-Portbindung genügt. Ist `17777` auf deinem Arbeitsplatz belegt, wähle einen freien lokalen Port und verwende ihn auch in der Browseradresse. Melde dich mit deinem neuen Dashboard-Konto an.

## Manuell aus dem Quellcode installieren

**Ohne Docker.** Du brauchst Linux, Git, Python ab 3.12 mit `venv` und `pip` sowie Internetzugang für die Python-Pakete. Führe die Befehle als normaler Benutzer aus. Wähle ein Arbeitsverzeichnis, in dem es noch kein Unterverzeichnis `samuel` gibt.

```bash
git clone --branch v2.0.0a61 --depth 1 https://github.com/Alexander-Benesch/S.A.M.U.E.L. samuel
cd samuel
bash ./install.sh
source .venv/bin/activate
samuel --version
```

Erwartete Ausgabe: `samuel 2.0.0a61`. Das Skript installiert S.A.M.U.E.L. in die virtuelle Umgebung dieses Checkouts und initialisiert die lokale Konfiguration.

### Lokale Ausführung von Projekttests wählen

Wähle im Dashboard unter **Einrichtung → Weitere Projekteinstellungen → Prüfweg für das Projekt** zwischen „Ohne lokale Projekttests und Importe“ und „Eingerichtete Projekttests und Importe lokal ausführen“. Bei einer Neuinstallation ist die erste Option ausgewählt. Speichere im Einrichtungsmodus, starte Dienst, Dashboard sowie laufende Watch-/Night-Prozesse neu und prüfe die wirksame Einstellung mit `samuel doctor`. Der Einzelaufruf liest sie beim Start. Beim Update bleiben eine gespeicherte Wahl und der lokale Prüfweg einer bestehenden a52-Prüfpolicy mit Runner-Version, eigenem Testbefehl oder gebundener Toolchain erhalten. Die Werkzeugprobe im lokalen Betrieb belegt die Verfügbarkeit des Runners. Projektpakete, Datenbank, Dienste und Testdaten müssen für das jeweilige Projekt bereitstehen.

Gate 11 prüft alle verbindlichen Kriterien. Geeignete Datei-, Diff- und Inhaltsnachweise sowie eine ausdrücklich begründete fachliche Abnahme am konkreten Änderungsstand bleiben möglich. Ist ein Funktionstest zwingend und fehlt ein geeigneter Prüfweg, stoppt die Planung vor der menschlichen Freigabe. Ein vorhandener PR-Pflichtjob schützt den Merge. Eine grüne CI-Zusammenfassung belegt für sich keinen bestimmten Einzeltest. Aus fehlenden Tests folgt keine Aussage über Regressionsfreiheit. [Projekt und Prüfwerkzeuge im Handbuch](../operations/project.md)

Lege im selben Terminal den ersten Administrator an. Gib sein Passwort zweimal verdeckt ein.

```bash
samuel identity bootstrap --username admin --prompt-password
```

Bei einer frischen Installation ohne vorhandene Dashboard- oder API-Clients kannst du die lokale Anmeldung wie folgt aktivieren. Starte anschließend das Setup-Dashboard.

```bash
samuel identity cutover --client-inventory-confirmed --reason "Frische Installation ohne bestehende Clients"
samuel dashboard --configuration-mode setup --host 127.0.0.1 --port 7777
```

Öffne `http://127.0.0.1:7777` und melde dich als `admin` an. Läuft S.A.M.U.E.L. auf einem anderen Rechner, öffne auf deinem Arbeitsplatz mit `ssh -N -L 7777:127.0.0.1:7777 BENUTZER@HOST` einen Tunnel zum Server. Lass das Terminal mit dem Tunnel geöffnet, während du das Dashboard benutzt.

## Das erste Projekt einrichten

1. Lege deinen Repository-Zugang und den Zugang zum Modellanbieter bereit. Öffne die ausgegebene Adresse und melde dich mit deinem Dashboard-Konto an. Warte auf die Bestätigung des Hintergrundstarts. Bei lokalem Zugang zu einem entfernten Host läuft zusätzlich der SSH-Tunnel am Arbeitsplatz.
2. Wähle als Admin unter **1. Repository und Arbeitskopie** den Anbieter und gib Serveradresse, Repository und Zugangsdaten an. Für `https://gitea.example.org/team/mein-projekt` ist das Repository `team/mein-projekt`. Unter **Weitere Projekteinstellungen (optional)** kannst du einen Branch angeben. Lässt du das Feld leer, gilt der Standardbranch. Beim verwalteten Dockerweg erzeugt der Installer eine eigene Arbeitskopie unter `/srv/samuel/project`; der Container sieht sie als `/projects/codebase`. Zum Anlegen fehlender Workflow-Labels braucht das SCM-Konto Schreibrechte im gewählten Repository.
3. Wähle **Repository prüfen**. Bei einer **manuellen Projektbindung** öffne ein Terminal in der Arbeitskopie und führe `git rev-parse --show-toplevel` aus. Übernimm den vollständigen Pfad, beispielsweise `/opt/meine_codebasis`. Die native Einrichtung prüft den Checkout und bei erfolgreicher SCM-Abfrage dessen Repository. Bei Docker sind Hostquelle und eingebundener Containerpfad getrennte Angaben. `PROJECT_ROOT` bezeichnet den Pfad aus Sicht der laufenden Anwendung.
4. Wähle unter **2. Modellanbieter verbinden** in der ersten Zeile den erforderlichen Anbieter. Gib für einen neuen Cloud-Zugang den API-Key ein und klicke auf **Zugang prüfen und speichern**. Bei einem lokalen Anbieter kannst du stattdessen die Serveradresse angeben. Drei weitere Zeilen sind optional. Mit **Weitere hinzufügen** ergänzt du eine Zeile, solange noch ein anderer Cloud-Anbieter verfügbar ist. Speichere jeden gewünschten Zugang einzeln. Nach erfolgreicher Prüfung leert sich das Schlüsselfeld. Der gespeicherte Zugang bleibt erhalten.
5. Für die tägliche Arbeit empfehlen wir unter **3. Weitere Konten (optional)** ein Konto mit dem Profil **Operator**. Das Profil **Admin** legt mit einem freien Benutzernamen ein weiteres Administratorkonto mit vollen Rechten an. Das bestehende Konto und sein Passwort bleiben unverändert.
6. Wähle unter **Einrichtung prüfen und abschließen** die Schaltfläche **Prüfen und starten**. Beim verwalteten Weg führt der Installer die Projektprüfung und den Betriebsstart durch. Nach Bestätigung des Hintergrundstarts kannst du das Terminal schließen. Falls du einen SSH-Tunnel verwendest, lass ihn für den Browserzugriff offen. Die Anmeldung als Admin genügt für die Statusansicht.


- **Manuell:** Speichere die Konfiguration und beende das Setup-Dashboard mit `Strg+C`. Starte im selben Checkout mit aktivierter virtueller Umgebung `samuel dashboard --configuration-mode production --host 127.0.0.1 --port 7777`.

Beim ersten Betriebsstart prüft die Einrichtung die Definitionen der Workflow-Labels. Vorhandene Issues dürfen beispielsweise `status:wip` tragen. Du kannst ihre Labels für die Installation beibehalten. Im laufenden Betrieb kann ein aktiver Auftrag den Wechsel in die Admin-Einstellungen sperren.

Meldet das Dashboard **Installation fehlgeschlagen** oder **Abschluss nicht bestätigt**, prüfe das angezeigte Installationsprotokoll auf dem Dockerhost. Wähle **Betriebsstart erneut prüfen**. Gibt der Host das Formular nach einem Fehler vor der Registrierung frei, korrigiere die Angaben und wähle erneut **Prüfen und starten**. Beim erneuten Öffnen nach einem freigegebenen Fehlversuch zeigt das Formular die zuletzt gespeicherten Repository-Angaben einschließlich des CI-Prüfnamens. Eine vorhandene Arbeitskopie bleibt erhalten und muss zum Repository und Branch passen. Während der Übergabe bleiben die Felder gesperrt. Ist der Hintergrundprozess beendet, behebe die Ursache und führe denselben Installationsbefehl erneut aus. Beim separaten Docker-Start wiederholst du den ausgegebenen `start`-Befehl.

Bei Störungen nach dem Dienststart öffne **Fehlerbericht**. Wähle mit Diagnoserecht den betroffenen Versuch, prüfe die Vorschau und speichere sie lokal. Hänge die Textdatei selbst mit einer kurzen Beschreibung an.

Die Installation prüft ihre lokale Testausführung mit einer absichtlich fehlschlagenden und einer erfolgreichen Probe in einem temporären Verzeichnis. Das Zielrepository bleibt dabei unverändert. Enthält ein Auftrag ein `[TEST]`-Kriterium, braucht er einen ausführbaren Projekttest. Beim Planen wird der Aufruf geprüft, in Gate 11 läuft der ausgewählte Test am Kandidatenstand. Ein eigener Projektbefehl lässt sich über `test_cmd` mit dem Platzhalter `{test}` in der S.A.M.U.E.L.-Konfiguration `config/eval.json` hinterlegen. Setze bei einer neuen verwalteten Docker-Installation den eigenen Befehl auf dem Host in `/etc/samuel/config/eval.json`, solange die Einrichtung geöffnet ist und bevor du erstmals in den Betrieb wechselst. Erhalte die übrigen Felder der Datei. Der anschließende Start wählt den Runner anhand dieser Konfiguration. Der erforderliche CI-Status am Pull Request stammt aus der CI des Projekts.

Ein Anbieter genügt. Beim Abschluss sendet S.A.M.U.E.L. für den ersten Anbieter eine kurze Anfrage an das voreingestellte Modell. Das kann Kosten verursachen. Bei einem Fehler prüfe die Modellberechtigung und das Guthaben oder wähle einen anderen Anbieter. Planning, Implementation, Review, Healing und Evaluation übernehmen diesen Standard. Unter **Settings → LLM Task Configuration** kannst du im Leerlauf einzelne Aufgaben ändern. Dort lässt sich auch die Fallback-Reihenfolge bearbeiten. Unter **LLM & Kosten** sind Modellkatalog und Benchmarks getrennt aktualisierbar. Der öffentliche Katalog benötigt keinen Schlüssel. Für Benchmarks wird ein kostenloser OpenRouter-API-Key benötigt.

Die nächsten Schritte zeigt [Projekt anbinden und Betrieb starten](setup.md). Einzelheiten zu Projektpfaden, Berechtigungen, Branchschutz, Diensten und Fehlerdiagnose stehen in der [technischen Betriebsreferenz](quellen/install.md).

<!-- Ende Originaltext -->

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Erste Schritte](index.md) | [Weiter · Projekt anbinden und Betrieb starten](setup.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#installation-und-erstanmeldung) |
