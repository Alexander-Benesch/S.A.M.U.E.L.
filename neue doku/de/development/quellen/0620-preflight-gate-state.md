# Statische Preflight-Gates und expliziter Nichtausführungszustand

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Statische Preflight-Gates und expliziter Nichtausführungszustand**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 8d48b91478f7781d8b029335fabb8904041a7d69 -->
<!-- Originaldatei: docs/adr/0620-preflight-gate-state.md -->

Fachauszug aus `docs/adr/0620-preflight-gate-state.md`.

<!-- Anfang Originaltext -->

## Was geschieht vor der Testausführung?

Die statischen Vorprüfungen untersuchen den gebundenen Kandidaten vor dessen Importen und Tests. Scheitert eine im Profil verpflichtende Vorprüfung, startet kein Kandidatenprozess. Ein nachgelagerter Schritt kann deshalb als übersprungen erscheinen. Zum Nachweis eines erfolgreichen Tests gehören seine tatsächliche Ausführung und sein Ergebnis. [Kontrollen im Ablauf](../../assurance/gates.md)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#statische-preflight-gates-und-expliziter-nichtausführungszustand) |
