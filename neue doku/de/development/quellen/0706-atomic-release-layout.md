# Unveränderliche lokale Releases mit atomarem Aktivierungszeiger

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Unveränderliche lokale Releases mit atomarem Aktivierungszeiger**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: d5c212d1638cfa4e66b57251efbe6e27b05fe7c3 -->
<!-- Originaldatei: docs/adr/0706-atomic-release-layout.md -->

Fachauszug aus `docs/adr/0706-atomic-release-layout.md`.

<!-- Anfang Originaltext -->

## Was wird bei einem lokalen Update ausgetauscht?

Jede lokale Releaseversion besitzt ein eigenes Produktverzeichnis mit ihrer Laufzeitumgebung und ihrem Releasebeleg. Die Aktivierung wählt den geprüften Stand über einen atomaren Zeigerwechsel. Konfiguration, Geheimnisse, Zustandsdaten und Arbeitsbereiche haben eigene Speicherorte. Der aktive Produktstand und die weiterverwendeten Betriebsdaten lassen sich dadurch getrennt prüfen. [Versionswechsel am Host](../../operations/maintenance.md)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#unveränderliche-lokale-releases-mit-atomarem-aktivierungszeiger) |
