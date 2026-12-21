# Externe Kandidaten, CI-Läufe und Prüfaufträge

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Externe Kandidaten, CI-Läufe und Prüfaufträge**
<!-- /Pfadanzeige -->

Ein Team kann Code oder Ergebnisse aus vorhandenen Werkzeugen einbringen. Entscheidend ist, ob ein Anschluss einen Stand entgegennimmt, einen Lauf beobachtet oder eine Prüfung beauftragt.

Bei einer Bibliotheksmigration kann die CI einen erfolgreichen Lauf melden, während das Sicherheitsteam den Inhalt eines Scannerberichts noch prüft. Im CI-Lauf stehen Status und geprüfter Commit. Welche Schwachstellen der Scanner gefunden hat, liest das Sicherheitsteam in dessen Bericht.

## Funktionsweise

Die drei Anschlüsse greifen an unterschiedlichen Stellen ein. Beim ersten liegt Code vor, beim zweiten ein bereits ausgeführter Lauf. Beim dritten erteilt S.A.M.U.E.L. selbst einen Prüfauftrag.

### Einen externen Kandidaten bewerten

**Extern erstellter Code:** Ein geeigneter Git-Kandidat kann zur Prüfung eingereicht werden. Die passive Einreichung braucht einen menschlich freigegebenen Plan. Nach dem statischen Vorlauf bewertet der Core vorhandene Nachweise für genau diesen Vertrag und Commit. Fehlen sie, bleibt die Verifikation ausstehend. Die Einreichung startet weder einen Worker noch Healing und erzeugt keinen Pull Request.

### Vorhandene CI-Läufe beobachten

**Bereits ausgeführte CI-Jobs:** Der Gitea-Actions-Leser liest den angegebenen Lauf und vergleicht Jobstatus, Repository und Commit. Fehlende oder widersprüchliche Angaben bleiben sichtbar. Er startet dabei keinen Job. Er übernimmt nicht automatisch die fachlichen Einzelbefunde eines externen Scanners.

## Externe Prüfungen

Manchmal soll ein Werkzeug eigens für ein vereinbartes Kriterium tätig werden. Dann genügt es nicht, einen bereits abgeschlossenen CI-Lauf zu finden. Es muss nachvollziehbar sein, wer welche Prüfung für welchen Stand beauftragt hat und welche Antwort zu genau diesem Auftrag gehört.

**Beauftragte externe Prüfungen:** Ein gesonderter Gitea-Anschluss bindet Prüfauftrag, Werkzeug und Umgebung an die zurückgelieferten Ergebnisse. Er prüft deren Integrität, Aktualität und Zuordnung zum einzelnen Kriterium. Dieser Pfad ist implementiert, jedoch deaktiviert ausgeliefert und noch nicht betrieblich qualifiziert.

Externe Sandboxes oder Container allein beweisen keine vollständige Isolation von fremdem Code.

### Tests in einer separaten Arbeitskopie

Lokal prüft der Runner Importe und Tests in einer separaten Git-Arbeitskopie mit bereinigter Prozessumgebung. Je nach Projekt und verfügbarer Toolchain kann er beispielsweise Pytest, Jest, Go, Cargo oder Maven nutzen. Eine allgemeine Prozess-, Benutzer- oder Netzwerkisolation ist damit nicht gegeben. Die jeweiligen Ausführungs- und Vertrauensgrenzen müssen gesondert bewertet werden.

Ausführungskonfiguration (`config/execution.json`) · [Sicherheitsmodell](../reference/quellen/readme-technical.md#13-security-model)

[Integrationsmöglichkeiten und Grenzen](../development/quellen/technical-overview.md#welche-integration-heute-was-bedeutet)

## Issues und Pull Requests in Gitea und GitHub

Das SCM verwaltet Issue, Kommentare, Branch, Commit und Pull Request. Im Referenzworkflow liest S.A.M.U.E.L. den Auftrag und veröffentlicht Plan und Änderung über den konfigurierten Zugang. Eine Planfreigabe verlangt das für diesen Anschluss vorgesehene authentisierte Ereignis und einen berechtigten Akteur. Die unterstützten Evidence- und Mergeoperationen unterscheiden sich je Anbieter. [SCM-Anschlüsse und Berechtigungen](../development/integrations.md)

## Der Bericht zum richtigen Commit

Bei einem aktualisierten Lockfile kann die CI noch den vorigen Commit anzeigen. Repository, Lauf und Commit zuerst zuordnen. Inhalt und Reichweite eines Scannerberichts beurteilt weiterhin das zuständige Fachwerkzeug. Ein vereinbartes manuelles Kriterium hält die menschliche Entscheidung für den konkreten Prüfgegenstand fest.

## Anwendung und Referenz

[Anschlüsse und Vertrauensgrenzen](../development/integrations.md) · [Funktionsübersicht](features.md)

[Technisch vertiefen · Externe Prüfungen und SCM anbinden](../development/integrations.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#externe-kandidaten-ci-läufe-und-prüfaufträge) |
