# Architektur und Schnittstellen

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → **Architektur und Schnittstellen**
<!-- /Pfadanzeige -->

Diese Referenzen ergänzen die [Bereichsübersicht](../index.md). Sie erschließen die geltenden Fachtexte. Bei einem redaktionellen Auszug ist die zugehörige Repositoryquelle angegeben.

## Komponenten und Erweiterungsgrenzen

Der Überblick zeigt den Weg eines Auftrags durch Core, Worker und externe Werkzeuge. Der Erweiterungsvertrag beschreibt, welche Daten ein unabhängiger Verbraucher annehmen und zurückgeben kann.

- [Technischer Überblick](technical-overview.md) — `docs/TECHNICAL_OVERVIEW.md`
- [S.A.M.U.E.L. v2 — Zielarchitektur](samuel-architecture-v2-1.md) — `docs/SAMUEL_ARCHITECTURE_V2.1.md`
- [Produktgrenze, Standard-Integrationsprofil und Referenzbetrieb](0678-product-boundary-and-integration-profile.md) — `docs/adr/0678-product-boundary-and-integration-profile.md`
- [Öffentlicher Extension-Datenvertrag](extension-contract.md) — `docs/EXTENSION_CONTRACT.md`

## Entscheidungen, Identität und Prüfungen

Hier steht, welche Prüfung über den Kandidaten entscheidet, wie eine Aktion autorisiert wird und warum die Ausführungsumgebung für das Ergebnis wichtig ist.

- [Freigabeautorität an gebundene Gates, Score als Beobachtung](0399-score-authority.md) — `docs/adr/0399-score-authority.md`
- [Lokaler Dashboard-Identity-Provider und expliziter Legacy-Cutover](0422-local-dashboard-identity.md) — `docs/adr/0422-local-dashboard-identity.md`
- [Gemeinsamer Worktree-Manager mit Run- und Verifikationsprofil](0618-worktree-manager.md) — `docs/adr/0618-worktree-manager.md`
- [Ausführungsumgebung und Isolationsgrenzen](0619-candidate-sandbox.md) — `docs/adr/0619-candidate-sandbox.md`
- [Statische Preflight-Gates und expliziter Nichtausführungszustand](0620-preflight-gate-state.md) — `docs/adr/0620-preflight-gate-state.md`

## Laufzeit, Diagnose und Versionswechsel

Diese Verträge erklären, wo Zustände liegen, wie Bereitschaft beurteilt wird und wie ein installierter Stand aktiviert wird.

- [Versionierter SQLite-State für Beobachtungen, Projektionen und Workflow-Autorität](0482-runtime-state-store.md) — `docs/adr/0482-runtime-state-store.md`
- [Installierter Console-Entry-Point als einzige Betriebsgrenze](0583-installed-cli-entrypoint.md) — `docs/adr/0583-installed-cli-entrypoint.md`
- [Technische Gesundheit, Betriebsbereitschaft und Qualification getrennt projizieren](0693-health-readiness-qualification.md) — `docs/adr/0693-health-readiness-qualification.md`
- [Unveränderliche lokale Releases mit atomarem Aktivierungszeiger](0706-atomic-release-layout.md) — `docs/adr/0706-atomic-release-layout.md`
- [Technische Verträge nach Komponente](readme.md) — `docs/adr/README.md`

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#architektur-und-schnittstellen) |
