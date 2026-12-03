# Gemeinsamer Worktree-Manager mit Run- und Verifikationsprofil

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Gemeinsamer Worktree-Manager mit Run- und Verifikationsprofil**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 36e16dde60009cdac2265885772614bd320b4672 -->
<!-- Originaldatei: docs/adr/0618-worktree-manager.md -->

Fachauszug aus `docs/adr/0618-worktree-manager.md`.

<!-- Anfang Originaltext -->

## Welche Arbeitskopie gehört zum Versuch?

Der beschreibbare Run-Worktree gehört zu Versuch, Branch und Basisrevision. Umsetzung, mögliche Reparatur und PR-Abschluss verwenden diesen Arbeitsstand. Für die Verifikation wird eine eigene kurzlebige Arbeitskopie am exakten Kandidaten-Commit bereitgestellt. Ein unklarer Zustand des Arbeitsbaums kann zur Untersuchung in Quarantäne verbleiben. [Arbeitsbereiche und Wiederherstellung](../../operations/restore.md)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#gemeinsamer-worktree-manager-mit-run--und-verifikationsprofil) |
