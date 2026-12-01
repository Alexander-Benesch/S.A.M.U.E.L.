# Audit-Ereignisse einer OWASP-Risikokategorie zuordnen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Audit-Ereignisse einer OWASP-Risikokategorie zuordnen**
<!-- /Pfadanzeige -->

Das Audit kann Ereignisse nach OWASP-Risikokategorien gruppieren. Eine Änderung der Zuordnung beeinflusst, unter welchem Risiko ein Ereignis erscheint. Prüfresultate, Berechtigungen und Freigaben behalten ihre eigene Auswertung.

## Eine Zuordnung anpassen

1. **Ereignis bestimmen.** Kategorie und Ereignisnamen aus der tatsächlichen Ereignisquelle ermitteln. In der ausgelieferten Zuordnung gehört beispielsweise `workflow` mit `resume_clear` zum Risikoschlüssel `identity_privilege_abuse`.
2. **Produktdaten ändern.** In `samuel/core/compliance/owasp.json` bezeichnet `categories` die Risikokategorien mit ID, Schlüssel, Name und Beschreibung. Für einen konkreten Treffer werden `cat`, `evt` und `risk` zusammen angegeben. Der Risikoschlüssel muss zur gewünschten Kategorie passen. Diese Daten werden mit der Produktversion ausgeliefert.
3. **Priorität prüfen.** In `samuel/core/owasp.py` sucht `classify(cat, evt)` zuerst die genaue Zuordnung, anschließend den Rückfallwert der Kategorie. Ohne Treffer liefert die Funktion `None`. Einen kategorieweiten Rückfallwert nur ändern, wenn er auch für andere Ereignisse dieser Kategorie gelten soll.
4. **Bestehende Auswertungen prüfen.** Bei umbenannten Schlüsseln und IDs die Tabellen `legacy_keys` und `legacy_ids` berücksichtigen. Alte Auditdaten sollen weiterhin interpretierbar bleiben.

## Ergebnis im Entwicklungscheckout prüfen

Für das vorhandene Beispiel mit der eingerichteten Python-Umgebung:

```bash
.venv/bin/python -c 'from samuel.core.owasp import classify; print(classify("workflow", "resume_clear"))'
.venv/bin/python -m pytest -q samuel/slices/audit_trail/tests/test_owasp.py samuel/slices/audit_trail/tests/test_bridge.py tests/test_compliance_loading.py tests/test_compliance_mapping.py
```

Der erste Aufruf gibt im beschriebenen Stand `identity_privilege_abuse` aus. Bei einer neuen Zuordnung den genauen Treffer, den Rückfallwert und ein unbekanntes Ereignis prüfen. Die Audit-Tests untersuchen außerdem die Verarbeitung im Ereignispfad. Eine Risikoklassifikation ist eine Einordnung des Ereignisses. Für einen konkreten Sicherheitsbefund oder eine Konformitätsbewertung sind weitere Nachweise erforderlich.

[Sicherheitsbefunde und Compliance-Zuordnungen lesen](../assurance/security.md) · [Auditnachweise für eine Änderung prüfen](../assurance/evidence.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#audit-ereignisse-einer-owasp-risikokategorie-zuordnen) |
