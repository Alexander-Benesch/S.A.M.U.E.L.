# Voreinstellungen der Funktionsschalter

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Voreinstellungen der Funktionsschalter**
<!-- /Pfadanzeige -->

Die Tabelle gibt die 16 ausgelieferten Werte aus `config/features.json` in **v2.0.0a61** wieder. Die Bezeichnung beschreibt das zugehörige Thema. Ob ein Schalter den erwarteten Schritt in der Installation beeinflusst, hängt von seinem Verbraucher und dem Workflowprofil ab. Für die Auswertung in einem Auftrag gibt es die Anleitung [Funktionsschalter verstehen und prüfen](../operations/feature-flags.md).

| Technischer Name | Ausgeliefert | Zugehörige Funktion |
| --- | --- | --- |
| `eval` | Ein | Auswertung nach der Codebearbeitung |
| `watch` | Ein | Überwachung von Issues im Watch-Betrieb |
| `healing` | Ein | Reparaturversuch bei einem geeigneten Kriterienfehler |
| `auto_issues` | Aus | Automatische Erstellung von Issues |
| `changelog` | Aus | Erzeugung eines Änderungsprotokolls |
| `auto_implement_llm` | Ein | Codebearbeitung durch den Referenz-Worker mit einem Sprachmodell |
| `auto_merge_pr` | Aus | Automatische Übernahme eines dafür freigegebenen Pull Requests |
| `expected_head_merge_qualified` | Aus | Qualifikationsangabe für einen SCM-Merge, der an den erwarteten Commit gebunden ist |
| `hallucination_guard` | Ein | Plausibilitätsprüfung im Rahmen des Hallucination Guard |
| `sequence_validator` | Ein | Prüfung der erwarteten Ereignisfolge |
| `scope_guard` | Ein | Abgleich mit dem erlaubten Änderungsumfang |
| `acceptance_check` | Ein | Prüfung der vereinbarten Akzeptanzkriterien |
| `llm_attribution` | Ein | Zuordnung der Modellbeteiligung, verwaltet in der Compliance-Ansicht |
| `health_checks` | Ein | Zustandsprüfungen beim Start |
| `architecture_context` | Ein | Architekturkontext für die Bearbeitung |
| `scm_activity_polling` | Aus | Nachträgliches Einlesen unterstützter SCM-Aktivität mit Gitea. Bei GitHub den Webhook für die Rückmeldung prüfen |

## Welche Schalter liest der Produktcode?

Direkte benannte Abfragen sind für `healing`, `auto_implement_llm`, `scope_guard`, `llm_attribution`, `scm_activity_polling`, `auto_merge_pr` und `expected_head_merge_qualified` belegt. Beispielsweise liest der Planer `scope_guard` bei der Planprüfung. Die spätere Prüfung des tatsächlichen Diffs gegen den erlaubten Umfang besitzt einen eigenen Vertrag.

Für `eval`, `watch`, `auto_issues`, `changelog`, `hallucination_guard`, `sequence_validator`, `acceptance_check`, `health_checks` und `architecture_context` ist in diesem Stand keine direkte namensgebundene Schaltwirkung über `feature_flag` im operativen Python-Code belegt. Namen im Dashboard und ausgelieferte Werte allein reichen dafür nicht aus. Beim Watch-Betrieb sind etwa der gestartete Betriebsmodus und das gewählte Workflowprofil zu prüfen.

**Quelle für die Voreinstellungen.** Für einen technischen Vergleich steht die ausgelieferte Konfigurationsdatei (`config/features.json`) bereit. Für die Bewertung eines konkreten Merges führt die [Anleitung zum Review und Abschluss](../workflows/review.md) durch die erforderlichen Entscheidungen.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#voreinstellungen-der-funktionsschalter) |
