# Installation und Erstanmeldung

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Erste Schritte](index.md) → **Installation und Erstanmeldung**
<!-- /Pfadanzeige -->

<!-- Originaldatei: docs/INSTALL.md -->
<!-- Quellenfassung: ce37b8f9088900ce34b99864f78906491089bae2 -->

<!-- Anfang Originaltext -->

Diese Anleitung gilt für eine neue Testinstallation der öffentlichen Alpha **v2.0.0a59**. Für einen Linux-Server empfehlen wir das fertige Docker-Image. Wer S.A.M.U.E.L. ohne Docker ausführen oder am Quellcode arbeiten möchte, kann dieselbe Version manuell mit Python installieren. [Release und Downloads auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a59)

## Öffentliche Alpha auf einem Docker-Host installieren

**Empfohlen.** Du brauchst einen Linux/amd64-Host mit Docker Engine ab 26, dem Compose-Plugin ab 2.26, Internetzugang und `sudo`. Mit `docker version` und `docker compose version` kannst du die vorhandenen Versionen prüfen. Öffne auf dem Zielhost ein interaktives Terminal und führe in einem eigenen Verzeichnis diesen Befehl aus.

Für den ersten Auftrag müssen nach der Installation standardmäßig mindestens **640 MiB** auf dem Workspace-Dateisystem frei sein (512 MiB Mindestplatz und 128 MiB je neuer Arbeitskopie). Aktive Reservierungen kommen hinzu. Bei knappem Platz nennen Einrichtung und Doctor den betroffenen Pfad und den benötigten freien Speicher. Auf dem Dockerhost zeigt `df -h /srv/samuel/workspaces` den freien Platz am Standardpfad.

```bash
curl --proto '=https' -fsSL https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/download/v2.0.0a59/samuel-install.sh -o samuel-install.sh && sudo bash samuel-install.sh
```

Der Installer prüft die signierten Release-Dateien und lädt das öffentliche Image `ghcr.io/alexander-benesch/samuel:v2.0.0a59` anhand seines Digests. Dafür brauchst du weder ein GitHub-Konto noch eine Registry-Anmeldung.

### Was du im Terminal eingibst

| Anzeige | Was du eingibst und warum |
|---|---|
| `[sudo] password for …:` | Falls Linux fragt, gib dein Linux-Passwort ein, damit der Installer Docker und die Systemverzeichnisse einrichten kann. Die Eingabe bleibt unsichtbar. |
| `Anmeldename [admin]:` | Mit Enter übernimmst du `admin`. Du kannst einen eigenen Namen für die Anmeldung am Dashboard eingeben. |
| `Freier Dashboard-Hostport:` | Erscheint bei einem belegten Port. Wähle einen freien TCP-Port auf dem Dockerhost, beispielsweise `7780`. Du kannst ihn auch beim Start vorgeben, etwa mit `sudo bash samuel-install.sh --port 7780`. |
| `Neues Dashboard-Passwort:` / `Dashboard-Passwort wiederholen:` | Wähle für dein Dashboard-Konto ein Passwort mit 12 bis 1024 Zeichen und gib es zweimal verdeckt ein. Bei einem Fehler fragt der Installer erneut. |

Die Meldungen über Bootstrap, Download und Signaturprüfung verlangen keine Eingabe. Der erste Download kann mehrere Minuten dauern. Während der Wartungsprüfung kann die erste Antwort bis zu 180 Sekunden dauern. `SCM not configured` ist an dieser Stelle zu erwarten. Das Repository wird später im Dashboard eingerichtet.

Bei einer Unterbrechung denselben Installer erneut starten. Er übernimmt Kontonamen und Port aus der begonnenen Einrichtung.

Bei einem Abbruch steht der genaue Pfad zum **Installationslog** in der letzten Terminalmeldung. Öffne diese Datei auf dem Dockerhost mit `sudo less /var/log/samuel-install.XXXXXXXX.log` und ersetze den Beispielpfad durch den angezeigten Pfad. Das Log enthält die Installationsphasen, den Abbruchgrund, verfügbare technische Fehlerursachen und den Exitcode. Jeder Aufruf erhält eine eigene Datei. Passwörter, Tokens und Terminaleingaben werden nicht mitgeschrieben.

### Das Setup-Dashboard öffnen

Warte auf die Ausgabe „3. Dashboard öffnen“. Die folgenden Beispiele verwenden den Standardport. Wenn du einen anderen gewählt hast, nutze den ausgegebenen SSH-Befehl und die angezeigte Adresse. Docker veröffentlicht den Dashboard-Port auf dem Zielhost unter `127.0.0.1:7777`. Auf diesem Host öffnest du `http://127.0.0.1:7777` direkt.

**Bei einem entfernten Dockerhost** den folgenden Befehl auf deinem Arbeitsplatz ausführen. Ersetze `BENUTZER@HOST` durch denselben SSH-Zugang, mit dem du auf den Dockerhost kommst.

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:17777:127.0.0.1:7777 BENUTZER@HOST
```

Lass den Tunnel geöffnet und rufe auf dem Arbeitsplatz `http://127.0.0.1:17777` auf. SSH muss auf dem Dockerhost erreichbar sein und TCP-Portweiterleitung erlauben. Die bestehende Docker-Portbindung genügt. Ist `17777` auf deinem Arbeitsplatz belegt, wähle einen freien lokalen Port und verwende ihn auch in der Browseradresse. Melde dich mit deinem neuen Dashboard-Konto an.

## Manuell aus dem Quellcode installieren

**Ohne Docker.** Du brauchst Linux, Git, Python ab 3.12 mit `venv` und `pip` sowie Internetzugang für die Python-Pakete. Führe die Befehle als normaler Benutzer aus. Wähle ein Arbeitsverzeichnis, in dem es noch kein Unterverzeichnis `samuel` gibt.

```bash
git clone --branch v2.0.0a59 --depth 1 https://github.com/Alexander-Benesch/S.A.M.U.E.L. samuel
cd samuel
bash ./install.sh
source .venv/bin/activate
samuel --version
```

Erwartete Ausgabe: `samuel 2.0.0a59`. Das Skript installiert S.A.M.U.E.L. in die virtuelle Umgebung dieses Checkouts und initialisiert die lokale Konfiguration.

### Lokale Ausführung von Projekttests wählen

Wähle im Dashboard unter **Einrichtung → Prüfweg für das Projekt** zwischen „Ohne lokale Projekttests und Importe“ und „Eingerichtete Projekttests und Importe lokal ausführen“. Bei einer Neuinstallation ist die erste Option ausgewählt. Speichere im Einrichtungsmodus, starte Dienst, Dashboard sowie laufende Watch-/Night-Prozesse neu und prüfe die wirksame Einstellung mit `samuel doctor`. Der Einzelaufruf liest sie beim Start. Beim Update bleiben eine gespeicherte Wahl und der lokale Prüfweg einer bestehenden a52-Prüfpolicy mit Runner-Version, eigenem Testbefehl oder gebundener Toolchain erhalten. Die Werkzeugprobe im lokalen Betrieb belegt die Verfügbarkeit des Runners. Projektpakete, Datenbank, Dienste und Testdaten müssen für das jeweilige Projekt bereitstehen.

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

1. Lege deinen Repository-Zugang und den Zugang zum Modellanbieter bereit. Öffne die ausgegebene Adresse und melde dich mit deinem Dashboard-Konto an. Auf einem entfernten Host bleibt der Installer während der Einrichtung im ersten Terminal offen, der SSH-Tunnel läuft in einem zweiten Terminal auf deinem Arbeitsplatz.
2. Gib Server und Repository an. Für `https://gitea.example.org/team/mein-projekt` ist das Repository `team/mein-projekt`. Ein leerer Branch übernimmt den Standardbranch. Beim verwalteten Dockerweg erzeugt der Installer eine eigene Arbeitskopie unter `/srv/samuel/project`; der Container sieht sie als `/projects/codebase`. Zum Anlegen fehlender Workflow-Labels braucht das SCM-Konto Schreibrechte im gewählten Repository.
3. Bei einer **manuellen Projektbindung** öffne ein Terminal in der Arbeitskopie und führe `git rev-parse --show-toplevel` aus. Übernimm den vollständigen Pfad, beispielsweise `/opt/meine_codebasis`. Die native Einrichtung prüft den Checkout und bei erfolgreicher SCM-Abfrage dessen Repository. Bei Docker sind Hostquelle und eingebundener Containerpfad getrennte Angaben. `PROJECT_ROOT` bezeichnet den Pfad aus Sicht der laufenden Anwendung.
4. Lege in der Einrichtung das separate Operator-Konto an. Wähle Modellanbieter und Modell, trage den passenden Zugang ein und klicke auf **Prüfen und starten**. Beim verwalteten Weg führt der Installer die Projektprüfung und den Betriebsstart durch. Danach kannst du den Installer schließen. Für Fernzugriff bleibt der Tunnel offen. Die Anmeldung als Admin genügt für die Statusansicht.


- **Manuell:** Speichere die Konfiguration und beende das Setup-Dashboard mit `Strg+C`. Starte im selben Checkout mit aktivierter virtueller Umgebung `samuel dashboard --configuration-mode production --host 127.0.0.1 --port 7777`.

Beim ersten Betriebsstart prüft die Einrichtung die Definitionen der Workflow-Labels. Vorhandene Issues dürfen beispielsweise `status:wip` tragen. Du kannst ihre Labels für die Installation beibehalten. Im laufenden Betrieb kann ein aktiver Auftrag den Wechsel in die Admin-Einstellungen sperren.

Meldet das Dashboard **Installation fehlgeschlagen** oder **Abschluss nicht bestätigt**, prüfe das Installer-Terminal und die dort genannte Protokolldatei. Behebe die gemeldete Ursache und führe nach Ende des vorherigen Installers denselben Installationsbefehl erneut aus. Beim separaten Docker-Start wiederholst du den ausgegebenen `start`-Befehl.

Die Installation prüft ihre lokale Testausführung mit einer absichtlich fehlschlagenden und einer erfolgreichen Probe in einem temporären Verzeichnis. Das Zielrepository bleibt dabei unverändert. Enthält ein Auftrag ein `[TEST]`-Kriterium, braucht er einen ausführbaren Projekttest. Beim Planen wird der Aufruf geprüft, in Gate 11 läuft der ausgewählte Test am Kandidatenstand. Ein eigener Projektbefehl lässt sich über `test_cmd` mit dem Platzhalter `{test}` in der S.A.M.U.E.L.-Konfiguration `config/eval.json` hinterlegen. Setze bei einer neuen verwalteten Docker-Installation den eigenen Befehl auf dem Host in `/etc/samuel/config/eval.json`, solange die Einrichtung geöffnet ist und bevor du erstmals in den Betrieb wechselst. Erhalte die übrigen Felder der Datei. Der anschließende Start wählt den Runner anhand dieser Konfiguration. Der erforderliche CI-Status am Pull Request stammt aus der CI des Projekts.

Ein Anbieter genügt. Beim Prüfen und Speichern sendet S.A.M.U.E.L. eine kurze Modellanfrage, für die Anbieterkosten entstehen können. Lässt du die Modell-ID leer, prüft die Einrichtung den Anbieterstandard. Planning, Implementation, Review, Healing und Evaluation übernehmen diesen Standard. Unter **Settings → LLM Task Configuration** kannst du im Leerlauf einzelne Aufgaben ändern. Dort lässt sich auch die Fallback-Reihenfolge bearbeiten. Unter **LLM & Kosten** sind Modellkatalog und Benchmarks getrennt aktualisierbar. Der öffentliche Katalog benötigt keinen Schlüssel. Für Benchmarks wird ein kostenloser OpenRouter-API-Key benötigt.

Die nächsten Schritte zeigt [Projekt anbinden und Betrieb starten](setup.md). Einzelheiten zu Projektpfaden, Berechtigungen, Branchschutz, Diensten und Fehlerdiagnose stehen in der [technischen Betriebsreferenz](quellen/install.md).

<!-- Ende Originaltext -->

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Erste Schritte](index.md) | [Weiter · Projekt anbinden und Betrieb starten](setup.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#installation-und-erstanmeldung) |
