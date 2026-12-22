# Self-Mode am Produktrepository betreiben

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Self-Mode am Produktrepository betreiben**
<!-- /Pfadanzeige -->

**Einsatz zurückgestellt.** Das Self-Profil ist im Code vorhanden. Der Betreiber hat seine Nutzung bis zur Stabilisierung von S.A.M.U.E.L. zurückgestellt. Die folgenden Schritte beschreiben das implementierte Verhalten für eine spätere Freigabe. [Einordnung und offene Fragen aus #1137](../overview/self-mode.md)

Im Self-Mode bearbeitet der Referenz-Worker einen Auftrag zum Quellcode von S.A.M.U.E.L. Der Betreiber benötigt den vorgesehenen Produktcheckout, einen Zugang zum zugehörigen SCM-Projekt und verwendbare Modellrouten. Vor dem Start prüfen, welche Codebasis die Installation tatsächlich als Projekt verwendet.

1. **Ausgangsstand prüfen.** Issue und Akzeptanzkriterien im Produktrepository kontrollieren. Im vorgesehenen Checkout Branch und Arbeitsbaum mit `git status --short --branch` lesen. Der Einzelstart erwartet normalerweise `main`. Die Self-Konfiguration kann Werte aus `.env.agent` übernehmen.
2. **Gezielten Auftrag starten.** Im eingerichteten Produktkontext `samuel --self run ISSUE` aufrufen und `ISSUE` durch die tatsächliche Issue-Nummer ersetzen. Der Schalter aktiviert den Self-Kontext. Die alleinige Auswahl einer Workflowdatei ist ein anderer Eingriff.
3. **Plan und Wirkung verfolgen.** Die berechtigte Person prüft die konkrete Planfassung und gibt sie im SCM frei. Im Dashboard und Pull Request Änderungsumfang, Akzeptanzkriterien, angewandtes Self-Prüfprofil und tatsächlichen Head kontrollieren. Das Self-Profil stößt nach Erzeugung des Pull Requests kein automatisches Produktreview an.
4. **Ergebnis übernehmen.** Offene Kriterien oder fehlende Pflichtprüfungen klären. Eine Änderung des Produktcodes wird als Kandidat beurteilt. Über den Wechsel der laufenden Installation entscheidet der Betreiber gesondert.

## Beispielauftrag für einen Modelladapter

Bei einer späteren Freigabe wäre der Adapter ein überschaubarer erster Gegenstand. Am Ergebnis ließe sich unabhängig vom Modellserver prüfen, ob S.A.M.U.E.L. eine unvollständige Antwort erkennt, bevor der nächste Arbeitsschritt sie als Grundlage verwendet.

**Illustratives Beispiel für die Zeit nach der Freigabe.** Ein Team möchte einen weiteren lokalen Modellserver anbinden. Er kann einen Textabschnitt liefern, obwohl die Generierung abgebrochen wurde. Der Adapter soll vollständige Antworten übernehmen und einen ausdrücklich unvollständigen Rücklauf als Fehler an die bestehende Aufrufkette melden.

1. **Plan prüfen.** Der Plan benennt den betroffenen Adapter, bei einem neuen Anbieter dessen Factory-Registrierung sowie die zugehörigen Tests. Der Mensch prüft vor der Freigabe, dass Änderungen an den allgemeinen Freigaberegeln für diese Aufgabe entbehrlich sind.
2. **Zwei Antworten nachstellen.** Ein Test liefert eine vollständige Antwort mit Modellkennung und Verbrauch. Ein zweiter liefert Text mit einem expliziten Abbruchsignal. Das erwartete Ergebnis ist im ersten Fall eine verwertbare Modellantwort, im zweiten ein typisierter Fehler. Der [ausführbare Ollama-Vergleich](../development/model-provider.md#eine-unterbrochene-modellantwort-erkennen) zeigt beide Ausgänge.
3. **Kandidaten beurteilen.** Im PR den tatsächlichen Diff mit den erlaubten Dateien vergleichen, die beiden Testergebnisse am Kandidaten lesen und das Self-Prüfprofil kontrollieren. Das Team organisiert das erforderliche Review am PR. Ein bestandener Adaptertest allein erlaubt noch keine Übernahme.
4. **Installation gesondert entscheiden.** Der geprüfte PR liefert einen Quellstand. Für die laufende Installation bleiben ein passender Release und der kontrollierte Versionswechsel erforderlich.

[Planfreigabe durchführen](../workflows/plan-approval.md) · [Versionswechsel am Host](maintenance.md) · [Self-Konfiguration und Branchprüfung](../reference/quellen/readme-technical.md#11-self-mode)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#self-mode-am-produktrepository-betreiben) |
