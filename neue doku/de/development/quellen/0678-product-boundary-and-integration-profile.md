# Produktgrenze, Standard-Integrationsprofil und Referenzbetrieb

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Produktgrenze, Standard-Integrationsprofil und Referenzbetrieb**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: c831d25329edd0d58e34994eff18316bc0016767 -->
<!-- Originaldatei: docs/adr/0678-product-boundary-and-integration-profile.md -->

Fachauszug aus `docs/adr/0678-product-boundary-and-integration-profile.md`.

<!-- Anfang Originaltext -->

## Klarstellungsnachtrag vom 30. August 2026 (#681)

- Das Dreiebenenmodell ist ein Architekturvokabular für austauschbare
  Nicht-Core-Capabilities, keine Pflicht, für jede Fähigkeit sofort drei
  Implementierungen zu bauen. Implementiert werden nur benötigte Ebenen. Ein
  externer Port entsteht bei einem realen zweiten Provider/Anwendungsfall oder
  früher wegen einer Security-/Authority-Grenze.
- Producer, Agenten und Provider erhalten keine implizite Autorität. Rechte,
  Credentials, Werkzeuge sowie Netz- und Dateizugriffe sind minimal,
  zweckgebunden, zeitlich beziehungsweise rungebunden und nachvollziehbar zu
  delegieren. Diese Anforderung macht S.A.M.U.E.L. nicht zum IAM-Provider.
- Self-Mode darf Änderungen am eigenen Core-Quellcode als normalen Candidate
  vorschlagen. Er darf die laufende Installation, Trust Roots, den Updatepfad
  oder die wirksame Freigabepolicy nicht selbst autorisiert überschreiben;
  Core-Updates bleiben operatorgebunden und durchlaufen den normalen
  PR-/Evidence-/Policy-Pfad.
- Subject-Bindung ist notwendig, aber für externe Evidence nicht hinreichend.
  Issuer/Vertrauensprofil, Provenance und Integrität, Policy, Tool- und
  Ausführungsumgebung, Freshness sowie Replay-Schutz gehören zum
  Annahmevertrag. Candidate und Producer autorisieren ihre eigene Evidence
  nicht allein durch deren Erzeugung.
- Betriebliche Wirksamkeitsclaims binden die nachgewiesene Kombination aus
  S.A.M.U.E.L.-Version, Policy, effektivem Modell/Provider,
  Prompt-/Agent-Konfiguration, Toolchain und Berechtigungsprofil. Wesentliche
  Änderungen erzwingen eine neue Evaluation, nicht automatisch einen neuen
  Produktrelease.
- Menschliche Zustimmung ist nur authentifiziert, aktions- und
  subjectgebunden sowie auditierbar autoritativ. Bestätigungswiederholung ist
  kein Ersatz für technische Policy.
- OpenTelemetry und die versionierten GenAI Semantic Conventions sind ein
  bevorzugter, reife- und privacyabhängiger Observability-Anschluss. Sie
  verleihen Telemetrie keine Freigabeautorität; sensible Inhalte bleiben
  opt-in.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#produktgrenze-standard-integrationsprofil-und-referenzbetrieb) |
