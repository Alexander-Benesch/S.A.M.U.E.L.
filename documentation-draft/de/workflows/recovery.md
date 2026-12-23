# Fehler behandeln und den richtigen Wiederanlauf wählen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Aufträge bearbeiten](index.md) → **Fehler behandeln und den richtigen Wiederanlauf wählen**
<!-- /Pfadanzeige -->

[Mein Auftrag steht](stopp.md) · [Fehlerbericht und DEBUG](../operations/debug.md) · [Technische Gründe](../reference/gruende.md)

Zuerst in Workflow, Probleme und SCM feststellen, welche Aktion bereits wirksam war. Normales Warten auf eine Freigabe braucht eine Entscheidung zum Plan oder Kriterium. Bei einem technischen Fehler ist dagegen der Zustand des Versuchs maßgeblich.

> **Drei mögliche Ausgänge desselben Auftrags.** Verwirft die neue Buchungslogik auch eine echte zweite Zahlung, untersucht das Team den fehlgeschlagenen Test. Ändert sich die fachliche Regel zur Zahlungskennung, muss der Plan neu beurteilt werden. Bricht nur die Verbindung beim Übertragen des Commits ab, prüft der Betreiber zuerst, ob der Commit den Arbeitsbranch bereits erreicht hat.

## Healing

Bei einem geeigneten, gebundenen Gate-11-Fehler kann der Worker einen Reparaturversuch durchführen. Den alten und den neuen Head auseinanderhalten. Der neue Kandidat durchläuft erneut den Gate-Lauf. Ein offenes manuelles Kriterium braucht die menschliche Entscheidung; ein Qualitätsscore löst keine Reparatur aus.

## Replan

Mit `samuel recovery inspect <Issue-Nummer>` oder im Dashboard den aktiven Versuch, seine Version und die zulässigen Aktionen lesen. Einen fachlich ungeeigneten Versuch ausdrücklich mit Grund beenden oder den vorgesehenen Neuplanungsweg verwenden. Die versionsgebundene Bedienung schützt vor Entscheidungen auf einer veralteten Ansicht. Bei einem Konflikt neu lesen. Für einen Ersatzplan ist auch im autonomen Profil eine neue menschliche Freigabe erforderlich. [Bedienhandlungen im Dashboard](../operations/quellen/dashboard.md#versuch-beenden-neu-planen-oder-technisch-fortsetzen-920)

## Resume

1. Nach einem Abbruch mit `samuel resume list --json` die gespeicherten Zwischenstände anzeigen. Den Schlüssel zum betroffenen Versuch auswählen und mit `samuel resume inspect CHECKPOINT_KEY --json` nachlesen, welcher Abschlussschritt offen blieb.
2. Arbeitskopie, Branch und Stand im SCM vergleichen. Fehlt etwa die Rückmeldung nach einem Push, zuerst nachsehen, ob genau dieser Commit bereits auf dem entfernten Branch liegt.
3. Bei mehreren offenen Arbeitsbereichen zuerst alle Zuordnungen prüfen und die Fortsetzung mit dem Betreiber klären. Auch mit Schlüssel kann die Prüfung andere aktive Arbeitsbereiche ohne Prozesssperre in Quarantäne versetzen. Ohne Schlüssel werden alle fortsetzbaren Zwischenstände berücksichtigt. [Wirkung der CLI-Befehle](../reference/cli.md#welcher-aufruf-verändert-den-zustand)
4. Nur wenn der geprüfte Zwischenstand als fortsetzbar ausgewiesen ist, `samuel resume attempt CHECKPOINT_KEY --json` mit seinem Schlüssel ausführen. Anschließend das Ergebnis im SCM nachlesen. Der Wiederanlauf setzt den unterstützten Abschlussschritt fort. Eine mitten im Aufruf abgebrochene Modellantwort lässt sich damit nicht wiederherstellen.

Bei einem zurückgespielten Datenbestand oder ungeklärter Herkunft zuerst [Restore und Zustandsabgleich](../operations/restore.md) durchführen. [Technische Checkpointverträge](../operations/quellen/state-store.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#fehler-behandeln-und-den-richtigen-wiederanlauf-wählen) |
