# Ausführungsumgebung und Isolationsgrenzen

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Ausführungsumgebung und Isolationsgrenzen**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: c09fb15cad580f6015b19fe3d8f908514aa90931 -->
<!-- Originaldatei: docs/adr/0619-candidate-sandbox.md -->

Fachauszug aus `docs/adr/0619-candidate-sandbox.md`.

<!-- Anfang Originaltext -->

Der lokale Verifikationspfad führt die vorgesehenen Tests und Importe in einem Arbeitsbaum des Kandidaten aus. Eine eingeschränkte Prozessumgebung begrenzt die vererbten Zugangsdaten. Sie entzieht einem Prozess allein keine Lese- und Schreibrechte seines Betriebssystembenutzers.

Für getrennte Ausführung besitzt S.A.M.U.E.L. einen Anschluss für gebundene Prüfaufträge. Er wird deaktiviert ausgeliefert. Eine betriebliche Qualifikation als isolierte Prüfumgebung ist offen. [Anschluss und Nachweisgrenzen](../integrations.md) · [Parameter und Ergebnisse](../../reference/adapter-ports.md#prüfadapter-und-externe-ausführung)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#ausführungsumgebung-und-isolationsgrenzen) |
