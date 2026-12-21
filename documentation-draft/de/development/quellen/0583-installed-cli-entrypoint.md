# Installierter Console-Entry-Point als einzige Betriebsgrenze

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Installierter Console-Entry-Point als einzige Betriebsgrenze**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 6b76233be21f2911a35faa9e9061b6578929ccc6 -->
<!-- Originaldatei: docs/adr/0583-installed-cli-entrypoint.md -->

Fachauszug aus `docs/adr/0583-installed-cli-entrypoint.md`.

<!-- Anfang Originaltext -->

## Auswirkungen

- Aktive Bedien- und Betriebsdokumentation verwendet ausschließlich `samuel`.
- Der systemd-Generator und die Platzhalter-Unit verwenden den absoluten
  installierten Script-Pfad.
- Das Runtime-Image startet und prüft Health über das installierte Script.
- Ein Regressionstest führt das Console-Script aus einem fremden Verzeichnis
  mit kollidierendem `samuel`-Paket aus und weist dessen Nichtimport nach.
- Der historische Modulpfad wird nicht entfernt, besitzt aber keine
  Betriebszusage.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#installierter-console-entry-point-als-einzige-betriebsgrenze) |
