# Lokaler Dashboard-Identity-Provider und expliziter Legacy-Cutover

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → [Architektur und Schnittstellen](index.md) → **Lokaler Dashboard-Identity-Provider und expliziter Legacy-Cutover**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 744daf98aece0c53c30215e43c9ccbc9812245eb -->
<!-- Originaldatei: docs/adr/0422-local-dashboard-identity.md -->

Fachauszug aus `docs/adr/0422-local-dashboard-identity.md`.

<!-- Anfang Originaltext -->

## Wie wird ein Zugriff autorisiert?

Für jede HTTP-Operation zählt die konkrete Berechtigung. Viewer lesen den reduzierten Status, Auditoren untersuchen Nachweise, Operatoren führen zugelassene Workflowaktionen und Providerproben aus. Administratoren verwalten lokale Identitäten und Sitzungen. Die Rollen sind kombinierbar. Automatisierte Clients erhalten ein eigenes, zeitlich und nach Berechtigungen begrenztes Token. [Rollen und Bedienung](../../operations/dashboard.md)

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Architektur und Zuständigkeiten](../architecture.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#lokaler-dashboard-identity-provider-und-expliziter-legacy-cutover) |
