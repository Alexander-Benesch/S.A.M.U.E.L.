# Integrieren und entwickeln

<!-- Pfadanzeige -->
[Startseite](../index.md) → **Integrieren und entwickeln**
<!-- /Pfadanzeige -->

Bei einem neuen Anschluss zuerst die benötigte Wirkung klären: Soll ein System Daten liefern, einen Auftrag ausführen oder eine Entscheidung tragen? Davon hängen Schnittstelle, Berechtigungen und Prüfweg ab.

## Vom Entwicklungscheckout zur Integration

Die Anleitungen beginnen mit der lokalen Prüfung. Für den nächsten Schritt den passenden Anschluss wählen: Modellanbieter, Prüfadapter, SCM, externer Consumer oder Ereignisempfänger.

- **Entwicklungsumgebung.** [Entwicklung einrichten und Änderungen prüfen](contributing.md). Für externe Consumer steht ein eigener [Datenvertrag](extensions.md) zur Verfügung.

- [Architektur und technischer Überblick](architecture.md) – vom Issue zum gebundenen Ergebnis, mit Zuständigkeiten, Nachrichtenbus und Laufzeitdaten.

- **Adapter und Erweiterungen.** [SCM, externe Ergebnisse und Prüfaufträge](integrations.md) oder [Adapter, Dokumentationsconsumer und Benachrichtigungen](extensions.md) wählen.

- [OWASP-Zuordnung anpassen](owasp.md) – ein Audit-Ereignis einordnen und das Ergebnis prüfen.

- [Adapterverträge im Produkt](../reference/adapter-ports.md) – Parameter, Rückgaben und Quellorte für Modell-, SCM-, Prüf- und Ereignisanschlüsse.


[Einen Modellanbieter einbinden und testen](model-provider.md) – Antwortvertrag implementieren, Anbieter registrieren und das Routing überprüfen.

## Welche Datei verarbeitet welche Daten?

Im [Modulverzeichnis des Produktpakets](module/index.md) führen die Fachbereiche zu jeder Datei unter `samuel/`. Pro Implementierungsmodul sind die Aufgabe, seine Schnittstellen und die im Code erkennbaren Übergaben beschrieben. Tests und Paketressourcen stehen beim zugehörigen Fachbereich.

- [Modellanbieter und Antwortformate](module/modell.md) · [Modellrouting, Budget und Prompts](module/routing.md)
- [Planung und Implementierung](module/planung.md) · [Prüflauf und Review](module/pruefung.md)
- [Core und Nachrichtenbus](module/kern.md) · [SCM und externe Prüfläufe](module/scm.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#integrieren-und-entwickeln) |
