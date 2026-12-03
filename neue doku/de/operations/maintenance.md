# Setup, Wartung und Versionswechsel

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Setup, Wartung und Versionswechsel**
<!-- /Pfadanzeige -->

Das Dashboard kann eine Änderung vorbereiten. Was anschließend am Installationsrechner passieren muss, hängt vom Ziel ab. Für einen neuen Modellprompt genügt im laufenden Betrieb eine Konfigurationssitzung im Leerlauf. Eine allgemeine Änderung an der Einrichtung führt über den Setupmodus. Für einen Versionswechsel braucht der Betreiber zusätzlich ein passendes Zielrelease, eine Sicherung und den zum Paket gehörenden Aufruf am Host.

Vor Arbeiten an der Installation die aktive Version, das verwendete Installationsverzeichnis und die laufenden oder wartenden Aufträge feststellen. So lässt sich nachher prüfen, ob das richtige Projekt auf dem erwarteten Stand weiterläuft.

## Setup oder Production

Für allgemeine Änderungen am Setup den zu Kit und Installationsquittung gehörenden `setup`-Aufruf verwenden, Einstellungen im geschützten Dashboard prüfen und ausdrücklich speichern. Danach den dazugehörigen `start`-Aufruf am Host ausführen. Projekt und Modus kontrollieren. Für reine LLM- und Promptänderungen im Leerlauf reicht die [Konfigurationssitzung](configuration.md). [Vollständiger Weg für Setup und Produktions-Freeze](../getting-started/quellen/install.md#43-dashboard-rekonfiguration-und-produktions-freeze)

## Version vorbereiten und aktivieren

1. In **Settings → Releaseupdate vorbereiten** die konkrete Zielversion auswählen. Releasequelle, aktive Identität, erforderliche Sicherungen und gemeldete Blockaden lesen.
2. Prüfen, ob das Manifest des Zielrelease die installierte Quellversion ausdrücklich zulässt. Das Manifest von a39 benennt beispielsweise keine zulässige Updatequelle.
3. Für ein zugelassenes Ziel am Host aus dem geprüften Bootstrap-Paket `sudo bash tools/samuel-container update --target <Release-ID>` ausführen. Die geprüfte Zielversion einsetzen. Außerhalb des Paketverzeichnisses den absoluten Pfad zum Werkzeug verwenden. Bei abweichendem Installationspräfix denselben Root verwenden und das angezeigte Ziel am Terminal bestätigen.

Die Wartungszulassung prüft den Zustand erneut. Unter den bestehenden Sperren erfolgen State- und Dateisicherung. Bei Erfolg Zielversion, Revision, Image und technische Readiness ablesen. Ein erfolgreiches Update schließt seine Wartung selbst. Das gilt unabhängig vom ausdrücklich benötigten Production-Start nach einer Erstinstallation.

### Lokales Release und Entwicklungscheckout

Für den separaten lokalen Releaseweg gelten Wheel, Runtime-Lock und verifizierter Launcher. `samuel-release stage` bereitet eine neue Umgebung vor. Erst nach den Versions-, Revisions- und Importprüfungen kann der Betreiber mit dem erwarteten bisherigen Ziel aktivieren. Ein systemd-Dienst verwendet den stabilen Launcher unter `/opt/samuel/current/bin/samuel`. Eine Vorschau der Unit ist mit `samuel install-service --mode dashboard` möglich. Der Betriebsweg mit passenden Hostrechten, gesonderten Datenpfaden und geschützter Konfiguration steht in der [Installationsreferenz](../getting-started/quellen/install.md). Der [Entwicklungscheckout](../development/contributing.md) dient der Arbeit am Quellstand. [Lokales Release und atomare Aktivierung](../reference/quellen/readme-technical.md#lokale-releasegrenze)

## Unterbrochene Wartung

Vorbereitungshash und den ausgegebenen Recoveryaufruf aufbewahren. Bei einem Abbruch zuerst prüfen, ob der ursprüngliche Vorgang noch läuft und welche Hostwirkung bereits eingetreten ist. Ist der frühere Operatorprozess beendet, im selben geprüften Bootstrap-Paket und mit demselben Installationspräfix `sudo bash tools/samuel-container update --recover-update <Vorbereitungshash>` verwenden. Den Hash aus der ursprünglichen Vorbereitung einsetzen. Hat die Metadatenübernahme bereits begonnen und entscheidet der Betreiber nach fehlgeschlagenem Zielstart ausdrücklich für die Wiederherstellung der Quellversion, im selben Paket `sudo bash tools/samuel-container update --restore-update <Vorbereitungshash>` aufrufen. Ziel, ursprüngliche Sicherung und offene Wartungsoperation vor der Bestätigung vergleichen. Danach den wiederhergestellten State mit dem SCM abgleichen. Zur Fortsetzung oder bestätigten Rücksicherung die an genau diese Vorbereitung gebundenen Aufrufe der [OCI-Updateanleitung](../getting-started/quellen/install.md#kontrolliertes-oci-update-und-gebundene-fortsetzung-1090) verwenden. Nach State-Restore gehören Identityprüfung und [Reconcile](restore.md) zur Wiederaufnahme. Der [Releasevertrag](quellen/container-release-operations.md) nennt die erlaubten Übergänge und die Grenzen der Alpha-Nachweise.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#setup-wartung-und-versionswechsel) |
