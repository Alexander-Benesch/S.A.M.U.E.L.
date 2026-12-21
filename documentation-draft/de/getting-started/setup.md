# Projekt anbinden und Betrieb starten

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Erste Schritte](index.md) → **Projekt anbinden und Betrieb starten**
<!-- /Pfadanzeige -->

Nach der ersten Anmeldung kennt S.A.M.U.E.L. das Teamprojekt noch nicht. Bevor der Dienst einen Auftrag bearbeiten kann, muss er drei Dinge zusammenbringen. Aus Gitea oder GitHub liest er das Issue. Ein Sprachmodell unterstützt Planung und Bearbeitung. Für die tatsächliche Änderung braucht der Worker auf dem Installationsrechner eine Arbeitskopie genau dieses Repositorys.

Die Zugänge trägt der Betreiber im Dashboard ein. Beim verwalteten Dockerstart legt der Installer die Arbeitskopie an. Bei einer manuellen Bindung bereitet der Betreiber den Checkout selbst vor.

## 4. SCM und Modellzugänge einrichten

Das Admin-Konto genügt. Unter **3. Weitere Konten (optional)** kannst du ein Operator-Konto für den Alltag anlegen. Nur der Admin sieht den Tab Einrichtung. Als Operator bearbeitest du die Modellrouten unter **Settings → LLM Task Configuration**. Als Admin kannst du beim verwalteten Docker-Installer auch später im selben Formular einen Zugang prüfen und speichern. Der Installer startet den Dienst mit dem neuen Zugang.

1. **Repository anbinden.** In *Einrichtung* Gitea oder GitHub wählen und Basisadresse, Repository (`owner/name`), Botidentität und Zugang eintragen. Den Zugang vom Betreiber des Zielrepositorys beziehen. Mit dem Verbindungstest den Zugriff prüfen. Der Bot braucht die für Issues, Kommentare, Branches und Pull Requests vorgesehenen Rechte.
2. **Pflichtprüfung und Labels vorbereiten.** Mit **Repository prüfen** den Zugriff und die vorhandenen Workflow-Labels prüfen. Fehlende Labels lassen sich mit Schreibrecht gezielt anlegen. Den Zielbranch schützen und den erwarteten CI-Status des Projekts prüfen. Bei einem erkannten Python-Projekt ohne Actions-CI lässt sich unter **CI für ein Python-Projekt vorbereiten** nach Eingabe des Runner-Labels der Diff ansehen und als Pull Request vorschlagen. Der Runner muss im SCM registriert sein und die Projektabhängigkeiten bereitstellen. Andere Sprachen können ihre eigene CI verwenden.
3. **Ereignisgesteuerten Betrieb einrichten, falls gewünscht.** Einen einzelnen Auftrag kannst du direkt per Issue-Nummer starten. Für Ereigniszustellung im SCM einen signierten Webhook auf den erreichbaren Produktpfad `/api/v1/webhook` anlegen und `SLICE_HMAC_KEY` als gemeinsames Secret setzen. Die Beobachtungen zu Konfiguration und Zustellung stehen unter **Diagnose**.
4. **Modellzugang speichern.** Wähle unter **2. Modellanbieter verbinden** in der ersten Zeile den erforderlichen Anbieter. Gib für einen neuen Cloud-Zugang den API-Key ein und klicke auf **Zugang prüfen und speichern**. Bei einem lokalen Anbieter kannst du stattdessen die Serveradresse angeben.
5. **Modellzuordnung kontrollieren.** Planning, Implementation, Review, Healing und Evaluation übernehmen den ersten geprüften Anbieter und dessen Modell. Drei weitere Zeilen sind optional. Mit **Weitere hinzufügen** ergänzt du eine Zeile, solange noch ein anderer Cloud-Anbieter verfügbar ist. Speichere jeden gewünschten Zugang einzeln. Nach erfolgreicher Prüfung leert sich das Schlüsselfeld. Der gespeicherte Zugang bleibt erhalten. Eigene Aufgabenrouten, Fallbacks und Prompts kannst du später unter **Settings → LLM Task Configuration** im Leerlauf bearbeiten. Bei OpenRouter lautet die mitgelieferte Modell-ID `anthropic/claude-sonnet-4.6`. Nach einer Katalogaktualisierung prüfst du die tatsächliche Erreichbarkeit mit **Diagnose → Modellzugänge live prüfen**. Für Planning, Implementation, Review, Healing und Evaluation erscheint jeweils das Ergebnis. Die Probe kann Anbieterkosten verursachen.

Vor dem ersten Auftrag auch das Testwerkzeug im Projekt und den nativen Pflichtcheck prüfen. Der erfolgreiche Verbindungstest zeigt, ob ein Zugang funktioniert. Das Ergebnis eines Projekttests steht erst nach seiner Ausführung fest. [Modellwahl und Proben](../overview/llm-routing.md)

Ist die Projektprüfung bestanden und der Dienst bereit, meldet die Einrichtung den Abschluss. Du kannst als Admin weiterarbeiten oder über **Abmelden und Konto wechseln** zu einem eingerichteten Operator wechseln. Unter **Status → Betrieb** erscheint der Einstieg für den ersten Auftrag. Bei einem offenen Pflichtbefund führt **Projektprüfung öffnen** zur Diagnose.

Die Dashboard-Anmeldung gilt für die Browsersitzung. Abmelden oder Widerrufen beendet den Zugriff sofort. Laufende Aufträge und der Watch-Dienst arbeiten unabhängig vom Dashboard weiter.

Nach der Einrichtung zeigt **Status → Befehle auf dem Host** die Aufrufe für Hilfe, Projektprüfung und Einzelstart. Auf dem Dockerhost genügt normalerweise `samuel --help` aus jedem Verzeichnis. Für Betriebsbefehle nutzt der Starter die vorhandene sudo-Berechtigung des Linux-Kontos. Ist der Name bereits belegt, nennt der Installer den verfügbaren Pfad. Nativ die installierte CLI im Suchpfad verwenden oder den ausgegebenen CLI-Pfad aufrufen.

Unter **Status → Automatische Verarbeitung** kann der Admin die Verarbeitung von `ready-for-agent` einschalten. Das Betriebsdashboard scannt dann im Hintergrund, auch nach Abmeldung oder Schließen des Browsers. Die Auswahl bleibt bei einem Dienstneustart erhalten. Der Watch-Dienst arbeitet geeignete Issues nacheinander ab, wartet an den vorgeschriebenen Freigaben und endet beim Ausschalten nach dem aktiven Arbeitsschritt. Im manuellen Betrieb startet `samuel run 42` gezielt Issue 42. `samuel watch --once` kann bereits markierte Issues bearbeiten.

SQLite ist eine dateibasierte Datenbank. S.A.M.U.E.L. legt sie beim Einrichten automatisch an. Sie speichert unter anderem, welcher Plan für welches Issue freigegeben wurde, welche Arbeitsschritte begonnen haben und welche Zustände nach einem Neustart noch geklärt werden müssen. Der Issue-Text und die Kommentare liegen im Repository-Dienst. Für die Standardeinrichtung liegt die Hauptdatei auf dem Dockerhost unter `/var/lib/samuel/samuel-state.sqlite3`, im Container unter `/app/data/samuel-state.sqlite3`. Nativ bestimmt `data_dir` den Ort.

Beispiel: Nach der Freigabe von Issue 42 bindet S.A.M.U.E.L. den Versuch an den freigegebenen Plan. Nach einem Neustart prüft es die gespeicherte Bindung, den aktuellen Repositoryzustand und vorhandene Checkpoints. Bei fehlendem oder inkonsistentem Nachweis bleibt die entsprechende Aktion gesperrt. Mit `samuel state status --read-only --json` lässt sich der bestehende Zustand prüfen. Bei vollem Datenträger oder fehlendem Schreibrecht zuerst Platz bzw. Rechte am gemeldeten Pfad prüfen. Bei Beschädigung oder unvollständiger Wiederherstellung den vorhandenen Datenstand sichern und den dokumentierten Restore- und Reconcile-Weg verwenden. Das Kopieren allein der geöffneten Hauptdatei erfasst ausstehende WAL-Daten nicht zuverlässig. [Tabellen, SQL-Schema, Sicherung und Wiederherstellung](../operations/quellen/state-store.md)

## 5. Projektbindung vorbereiten

Die Adresse in Gitea oder GitHub sagt dem Dienst, wo die Aufträge liegen. Jetzt erhält er den dazugehörigen Code. Für diese Kopie werden sowohl der Git-Stand als auch die Zugriffsrechte geprüft. Damit lässt sich vor dem Start feststellen, ob der Worker am vorgesehenen Projekt arbeiten kann.

**Verwalteter Dockerstart.** Bei **Prüfen und starten** erstellt der Installer den Checkout unter `/srv/samuel/project` und stellt ihn als `/projects/codebase` bereit. Nach der Bestätigung des Hintergrundstarts kannst du das Terminal schließen. Prüfe den Abschluss im Dashboard. Beim erneuten Öffnen nach einem freigegebenen Fehlversuch zeigt das Formular die zuletzt gespeicherten Repository-Angaben einschließlich des CI-Prüfnamens. Die folgenden manuellen Schritte gelten für einen selbst bereitgestellten Checkout.

**Eigener Docker-Checkout.** Auf dem Dockerhost einen neuen, ausschließlich für S.A.M.U.E.L. bestimmten Checkout anlegen. Dazu `git clone <HTTP(S)-Clone-URL> <neuer-Projektpfad>` mit der URL des Zielrepositorys ohne eingebettete Zugangsdaten ausführen. Nach der Installation zeigt der folgende Aufruf die Benutzer- und Gruppen-ID des geprüften Images:

```bash
image_ref=$(sudo sed -n 's/^SAMUEL_IMAGE=//p' /etc/samuel/compose.env)
sudo docker run --rm --network none --entrypoint id "$image_ref"
```

Dem neuen Checkout einschließlich seiner Git-Daten diese UID und GID zuweisen. Ausschließlich für den eigens angelegten Checkout am Host `sudo chown -R UID:GID /srv/PROJEKT` verwenden. Die beiden Zahlen und den geprüften Zielpfad vor dem Aufruf ersetzen.

Anschließend die Git-Prüfungen als Eigentümer des Checkouts ausführen. Im Projektverzeichnis `git remote get-url origin`, `git status --porcelain` und `git rev-parse HEAD` ausführen. Erwartet werden das konfigurierte Repository, keine Änderungsausgabe und die vollständige Commit-ID.

Die Elternverzeichnisse bis zur Wurzel müssen root gehören und dürfen für Gruppe und andere nicht schreibbar sein. Die Wurzel des Checkouts und `.git` müssen zur UID/GID der Runtime passen und dürfen ebenfalls keine Gruppen- oder Fremdschreibrechte haben. Bei der Prüfung helfen `namei -l /srv/PROJEKT/.git` und `stat -c "%u:%g %a %n" /srv/PROJEKT /srv/PROJEKT/.git`. Den eigenen Projektpfad einsetzen. Die Registrierung klont das Repository nicht und korrigiert keine Besitzrechte.

Im Setup Hostpfad, vollständigen Commit und Containerpfad eintragen und speichern. Kontrollieren, dass die angezeigte SCM-Identität zum Checkout gehört. Das Dashboard speichert die Vorbereitung. Erst die Hostregistrierung prüft den Checkout und stellt ihn der Runtime bereit.

**Verbindungen prüfen.** Mit **Repository prüfen** bestätigst du den Zugriff und siehst fehlende Workflow-Labels. Der erste Modellanbieter wird beim Abschluss der Standard für Aufgaben. Wähle **Zugang prüfen und speichern** für jede gewünschte Zeile. Die Aufgaben behalten ihre Zuordnung.

**Lokale Ausführung prüfen.** Die Grundprüfung führt eine negative und eine positive Probe in einem temporären Verzeichnis aus. Sie funktioniert unabhängig von der Sprache des Projekts. Für ein benanntes `[TEST]`-Kriterium muss der passende Projekttest ausführbar sein. Unter **Diagnose → Projekt erneut prüfen** findest du die Projektbefunde von `samuel doctor`. Der Branchschutz und der externe CI-Pflichtcheck betreffen den Merge.

**Testlauf vorbereiten.** Für ein Projekt mit Python-Unittest kann der Betreiber vor dem Start im vorhandenen `/etc/samuel/config/eval.json` den Wert `test_cmd` auf `python -m unittest {test}` setzen. Die übrigen Felder und Zugriffsrechte beibehalten. Der Selektor im Plan muss dazu passen, etwa `tests.test_ranking.TestRanking.test_tie` für eine entsprechend vorhandene Testmethode. Bei Pytest muss die passende Toolchain für den separaten Verifier bereitstehen. Nach dem Start mit `sudo docker exec samuel-samuel-1 samuel doctor` den wirksamen Runner und die Selektorform prüfen. [Pytest für ein OCI-Projekt vorbereiten](../operations/pytest-toolchain.md)

**Start nach dem Speichern.** Beim verwalteten Dockerweg übernimmt der Installer den Übergang in den Betrieb. Bei nativer Installation das Setup-Dashboard wie im Terminal angegeben beenden und mit derselben Konfiguration im Produktionsmodus starten.

**Kit mit getrenntem Registrierungsweg:** In der aktuellen Bash in das Verzeichnis der bereits geprüften Releaseassets wechseln. Auch nach einem Shellwechsel den bei der Installation unabhängig bestätigten SHA-256-Wert aus der Releaseübergabe bereithalten. Den Archivnamen einschließlich Endung aus dem zugehörigen geprüften Manifest übernehmen. Der folgende Block setzt beide Variablen neu und prüft vor dem Stoppen des Dienstes den Manifestinhalt gegen diesen bekannten Wert sowie das Vorhandensein des Archivs. Hostpfad, Containerpfad, Repository-URL und Commit durch die zuvor geprüften Werte ersetzen. Bei abweichendem Installationspräfix, Port oder Compose-Instanznamen dieselben Optionen wie bei der Installation angeben.

```bash
(
set -e
read -r -p 'Bereits bestätigter Manifest-SHA-256: ' manifest_sha256
[[ "$manifest_sha256" =~ ^[[:xdigit:]]{64}$ ]]
printf '%s  %s\n' "$manifest_sha256" release-manifest.json | sha256sum --check -
read -r -p 'Archivname aus dem geprüften Manifest: ' installer_archive
[[ -n "$installer_archive" && "$installer_archive" != */* && -f "$installer_archive" ]]
sudo docker compose --env-file /etc/samuel/compose.env \
  -f /etc/samuel/compose/docker-compose.yml stop samuel
sudo bash samuel-oci/tools/samuel-container project \
  --manifest "$PWD/release-manifest.json" --manifest-sha256 "$manifest_sha256" \
  --installer-archive "$PWD/$installer_archive" --compose-dir "$PWD" \
  --project-source /srv/samuel-projects/target \
  --project-target /projects/target \
  --project-repository https://scm.example/owner/repository \
  --project-revision '<vollständiger geprüfter Ausgangscommit>'
)
```

Erst nach erfolgreicher Registrierung den ausgegebenen Startaufruf verwenden. Die Registrierung bindet den geprüften Checkout an diese Installation.

## 6. Production ausdrücklich starten

Beim verwalteten Dockerstart die Abschlussmeldung im Installer und anschließend die Projektprüfung im Dashboard lesen. Beim **separat registrierten Kit** den ausgegebenen Startaufruf desselben Kits und Installationspräfixes verwenden. Für diesen Weg lautet die Kurzform:

```bash
sudo bash /pfad/zum/geprüften-bootstrap/tools/samuel-container start
```

Hostpfad, Containerpfad, Repository, Revision und angezeigten Digest vergleichen. Nur die tatsächlich geprüfte Vorbereitung bestätigen. Bei einer Abweichung Ursache und gespeicherte Vorbereitung berichtigen und den Start erneut ausdrücklich veranlassen.

**Erfolgskontrolle:** Im Dashboard Production, Projektbindung und Bereitschaft für den geplanten Auftrag kontrollieren. *Health* beschreibt den Dienstzustand, *Readiness* die jeweilige Voraussetzung und *Qualification* einen dokumentierten Nachweis für bestimmte Bedingungen. Der Start der Instanz ist abgeschlossen.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Installieren und erstmals anmelden](install.md) | [Weiter · Ersten Auftrag bearbeiten](first-run.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#projekt-anbinden-und-betrieb-starten) |
