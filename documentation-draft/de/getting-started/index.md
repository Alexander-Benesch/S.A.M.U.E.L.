# Erste Schritte

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Erste Schritte**
<!-- /Pfadanzeige -->

[Vom leeren Dockerhost bis zum geprüften Merge](pilot.md) · [Mein Auftrag steht](../workflows/stopp.md)

Hier richtet ein Team S.A.M.U.E.L. für sein erstes Softwareprojekt ein. Am Anfang steht eine Anwendung, deren Code bereits in Gitea oder GitHub liegt. Am Ende steht ein konkreter Auftrag. Das Team kann im Issue den vorgeschlagenen Plan lesen, ihn freigeben und im Pull Request sehen, welche Dateien sich geändert haben und wie die Prüfungen ausgefallen sind.

**Wer übernimmt welche Aufgabe?** Der Betreiber installiert S.A.M.U.E.L. und verbindet es mit dem Projekt. Dafür braucht er Zugriff auf den Linux-Rechner, auf dem der Dienst laufen soll. Der Verantwortliche für das Zielrepository stellt den Projektzugang bereit. Für die KI-gestützte Arbeit braucht das Team außerdem einen Zugang zu einem unterstützten Modellanbieter oder einen erreichbaren lokalen Modellserver. Wer später nur Aufträge bearbeitet, braucht diese Installation einmal für sein Projekt und kann anschließend beim [ersten Auftrag](first-run.md) einsteigen.

## Die drei Stationen

1. **[S.A.M.U.E.L. installieren und erstmals anmelden](install.md).** Den Installer aus dem GitHub-Release ausführen. Er lädt das öffentliche Docker-Image und führt durch die Einrichtung des Administratorkontos.
2. **[Das Projekt verbinden und den Betrieb starten](setup.md).** Im Dashboard gibt der Betreiber an, wo die Aufträge liegen und welches Sprachmodell sie bearbeiten soll. Auf dem Rechner bereitet er eine Arbeitskopie des Projektcodes vor. Beim Start verbindet S.A.M.U.E.L. diese Kopie mit dem angegebenen Repository. Im Dashboard lässt sich anschließend prüfen, ob der Dienst im Betriebsmodus für das richtige Projekt läuft.
3. **[Den ersten Auftrag begleiten](first-run.md).** In einem Testprojekt beschreibt das Team eine kleine Änderung als Issue und startet den Auftrag. Eine berechtigte Person liest den Plan und gibt ihn frei. Sobald der Worker Code und Tests bearbeitet hat, verfolgt das Team die Prüfungen bis zum Pull Request. Bei einer Übernahme lässt sich der zugehörige Commit nachlesen. Bleibt der Auftrag stehen, zeigt die Anleitung, wo der Grund zu finden ist.

Wer neu installiert, beginnt mit der [Installation des öffentlichen Docker-Images](install.md#öffentliche-alpha-auf-einem-docker-host-installieren). Wer sich bereits anmelden kann, aber noch kein Projekt verbunden hat, beginnt mit der [Projekteinrichtung](setup.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Handbuchstart](../index.md) | [Weiter · Installieren und erstmals anmelden](install.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#erste-schritte) |
