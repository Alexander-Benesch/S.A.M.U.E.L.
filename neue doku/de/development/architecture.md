# Architektur und Zuständigkeiten

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Architektur und Zuständigkeiten**
<!-- /Pfadanzeige -->

Für eine Änderung am Produkt ist entscheidend, welche Komponente einen Vorschlag erzeugt, welche die Regeln prüft und wo die externe Wirkung eintritt. Der mitgelieferte Worker ist ein konkreter Produzent. Auch ein von Menschen erstellter Commit kann zum Prüfgegenstand werden.

## Vom Auftrag zur Wirkung

| Station | Zuständigkeit | Was der nächste Schritt erhält |
| --- | --- | --- |
| SCM und Planung | Der SCM-Adapter liefert Issue und Basisstand. Der Planer klärt den Auftrag und erstellt den Plan. | Planfassung mit Umfang und Akzeptanzkriterien. |
| Freigabe und Implementierung | Der Core prüft die Zulassung. Der Referenz-Worker verwendet seine Modellroute und einen verwalteten Git-Arbeitsbereich. | Kandidat mit tatsächlich geändertem Code. |
| Prüfung | Der Prüfpfad bindet Vertrag, Basis, Head und Policy. Die Prüfer liefern begrenzte Befunde. | Entscheidungen am geprüften Stand, einschließlich ausstehender menschlicher Kriterien. |
| Abschluss | Die Workflowregeln vermitteln PR und gegebenenfalls Review. Das SCM erzwingt seine eigenen Mergebedingungen. | Nachgelesener PR- oder Merge-Stand beziehungsweise ein erkennbarer Blockiergrund. |

## Komponenten im Prozess

Die Anwendung läuft als ereignisgesteuerter Monolith. Ein *Command* fordert eine Handlung an. Ein *Event* meldet ein eingetretenes Ereignis. Der Bus verbindet sie mit registrierten Handlern. Fachlich getrennte Komponenten, die sogenannten Slices, verwenden die gemeinsamen Typen und Ports im Core. Die Initialisierung beim Start verdrahtet Handler, Konfiguration und konkrete Adapter. Für die Frage, welches Verhalten wirklich ausgelöst wird, sind diese Verdrahtung und das aktive Workflowprofil maßgeblich.

Registrierung im Bootstrap (`samuel/core/bootstrap.py`) · Bus (`samuel/core/bus.py`) · [Parameter und Ergebnisse der Adapter](../reference/adapter-ports.md) · Fachkomponenten (`samuel/slices`)

## Zustände und Vertrauensgrenzen

Der Laufzeitstand hält unter anderem Entscheidungen, Checkpoints und beabsichtigte externe Operationen. Nach einem Abbruch wird die tatsächliche Außenwirkung im SCM abgeglichen. Die Auditspur hält Ereignisse fest. Ein Replay dieser Ereignisse besitzt keine Freigabebefugnis. Ein separat aufrufbarer Codeanalyse-Handler und ein früherer Arbeitsbaum-Scorer gehören zum Codebestand. Für die ausgelieferte Entscheidung zählt der aktive Consumer. Die passive Evaluation verarbeitet Gate-Befunde. [Slice-Katalog und Zuordnung](../reference/quellen/readme-technical.md#6-slice-katalog-31-slices)

Für neue Produzenten zuerst die vorhandene Kandidaten- oder Evidence-Grenze verwenden. Der öffentliche Erweiterungsvertrag benennt die unterstützten Eingänge für externe Consumer.

[Implementierter Aufbau](quellen/technical-overview.md#aufbau-im-prozess) · [Laufzeitdaten](../reference/state.md) · [Integrationswege](integrations.md) · [Worker und Codekontext](../overview/reference-worker.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#architektur-und-zuständigkeiten) |
