# Sicherung, Restore und Abgleich mit dem SCM

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Sicherung, Restore und Abgleich mit dem SCM**
<!-- /Pfadanzeige -->

Nach dem Zurückspielen einer Sicherung können die lokale Installation und das Git-Repository unterschiedliche Stände zeigen. Ein Pull Request, den der Worker nach dem Sicherungszeitpunkt angelegt hat, kann in Gitea weiterhin offen sein. Deshalb vergleicht der Betreiber vor der Fortsetzung die wiederhergestellten Auftragsdaten mit der Arbeitskopie und dem tatsächlichen Stand im SCM.

Für diesen Abgleich werden mehrere Dinge gebraucht. Die Datenbank enthält die gespeicherten Aufträge und Entscheidungen. Die Git-Arbeitsbereiche, Konfigurationsdateien und das Auditprotokoll mit seinem ursprünglichen Schlüssel gehören ebenfalls zur Installation und brauchen eigene Sicherungen.

## Sicherung vorbereiten

1. Betriebszustand, Produktrevision, Projekt und offene Vorgänge feststellen. Für ein verwaltetes State-Backup `samuel retention backup --json` verwenden und die ausgegebene Referenz geschützt aufbewahren. Die SQLite-Backupfunktion berücksichtigt den laufenden Datenbankzustand.
2. Konfiguration, Secrets, Git-Arbeitsbereiche samt separater Registry sowie Auditdateien und deren ursprünglichen HMAC-Schlüssel im vorgesehenen Betreiberverfahren gesondert sichern. Den Zustand des externen SCM mitberücksichtigen. Beim Releasewechsel gelten zusätzliche gebundene Dateisicherungen.
3. Vor einer Wiederherstellung Quelle, Digest, Schema und Ziel der Sicherung überprüfen. Für die Aufbewahrungsplanung zeigt `samuel retention dry-run --json` die betroffenen Kategorien. Die ausgelieferte Konfiguration ist berichtend und hat einen globalen Ausführungsstopp.

## Laufzeitstand zurückspielen

1. Watch und Dashboard stoppen. Den gesicherten Datenbankpfad und den ursprünglichen *Witness* bereithalten. Dieser zur Instanz gehörende Nachweis und die Datenbank müssen zusammenpassen.
2. Im vorbereiteten Betreiberkontext `samuel state restore --source BACKUP.sqlite3 --json` ausführen. Für `BACKUP.sqlite3` den geprüften Pfad der Sicherung einsetzen.
3. Die gemeldete Operations-ID sowie die neue Instanz- und Epochenkennung festhalten. Mit der Operations-ID lässt sich der folgende Abgleich derselben Wiederherstellung zuordnen. Meldet die Instanz einen offenen Reconcile-Stopp, bleiben die noch ungeklärten Git-Aktionen vor dem Weiterbetrieb zu prüfen. [Voraussetzungen und verbindlicher Restoreablauf](quellen/state-store.md#migration-backup-restore-und-aufbewahrung)

## Vor der Wiederaufnahme

Mit `samuel state reconcile-scan --operation-id UUID --json` inventarisieren und `samuel state reconcile-status --operation-id UUID --json` lesen. Für jede offene Operation den nachweisbaren Ausgang in SCM und Arbeitsbereich prüfen, nach dem dokumentierten Verfahren klassifizieren und erst danach abschließen. Der State-Restore widerruft die lokalen Sitzungen und Automation-Token und setzt `recovery_pending`. Die Auditspur mit dem Originalschlüssel separat prüfen.

Den Objekttyp und -schlüssel aus dem Scan übernehmen. Für eine belegte Wirkung `verified_effect`, für eine belegte Abwesenheit `verified_absent` wählen. `abandoned` verlangt eine begründete Entscheidung zum Aufgeben der Operation. Die Platzhalter durch die Werte der eigenen Wiederherstellung ersetzen:

```bash
samuel state reconcile-classify --operation-id UUID --object-type TYPE --object-key KEY --classification KLASSIFIKATION --reason "Begründung mit Quellenbezug"
samuel state reconcile-status --operation-id UUID --json
```

Erst wenn der Status für alle offenen Einträge eine begründete Entscheidung ausweist, den Abgleich für dieselbe Operations-ID abschließen.

```bash
samuel state reconcile-complete --operation-id UUID --json
```

## Administratorzugang wiederherstellen

Nach dem abgeschlossenen Abgleich den lokalen Administrator im geschützten Betreiberkontext wiederherstellen. Die nur für den berechtigten Prozess lesbare Passwortdatei im Laufzeitverzeichnis bereitstellen. Den Namen des Administrators und den tatsächlichen Grund einsetzen.

```bash
samuel identity recover --username admin --password-file /run/samuel-admin-password --reason "Wiederherstellung nach geprüftem Restore" --json
```

Den gemeldeten Identitätszustand prüfen, neu anmelden und benötigte Automation-Token neu ausstellen. Meldet die CLI einen Auditfehler, zuerst `samuel identity status` auswerten und den Schreibfehler untersuchen. [Identity-Recovery im Installationsvertrag](../getting-started/quellen/install.md#44-lokale-dashboard-identitäten-und-cutover)

**Erfolgskontrolle:** Kein ungeklärter wirksamer Schritt, passende Projekt- und Runtimebindung, nachvollziehbarer Identityzustand und ein zulässiger Betreiberentscheid zur Fortsetzung. Bei einem offenen Versionswechsel den zugehörigen [gebundenen Update-Recoveryweg](maintenance.md) wählen. [Kommandos für Scan, Klassifikation und Abschluss](../reference/quellen/readme-technical.md#16-cli-reference)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#sicherung-restore-und-abgleich-mit-dem-scm) |
