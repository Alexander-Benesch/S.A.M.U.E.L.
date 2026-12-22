# LLM-Routing, Modellwahl, Prompts und Budgets

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **LLM-Routing, Modellwahl, Prompts und Budgets**
<!-- /Pfadanzeige -->

[Zur Funktionsübersicht](features.md)

Ein Entwicklungsteam kann seinen Auftrag von einem Modell planen, von einem zweiten Modell in Code umsetzen und von einem dritten prüfen lassen. Dazu ordnet der Betreiber jeder Aufgabe einen Anbieter, ein Modell und eine Arbeitsanweisung (*Prompt*) zu. S.A.M.U.E.L. wählt für den jeweiligen Aufruf die konfigurierte **Route**, berücksichtigt Zeitfenster und Ersatzanbieter und erfasst den Verbrauch.

Für die spätere Beurteilung sind drei Fragen wichtig. **Welche Route war vorgesehen? Welcher Aufruf fand tatsächlich statt? Was belegt sein Ergebnis?** Die Konfigurationsvorschau beantwortet die erste Frage. Aufrufdaten und Auditspur helfen bei der zweiten. Ob der entstandene Plan, Patch oder Review die Anforderungen erfüllt, prüfen die zuständigen Workflow-Schritte.

Für ein vorhandenes Modell führt die Anleitung [Modell und Prompt einstellen](../operations/configuration.md) durch die Einrichtung. Für einen neuen Anschluss beschreibt der Entwicklungsweg [Einen Modellanbieter einbinden und testen](../development/model-provider.md) den Vertrag und die Prüfung.

## Für jede Aufgabe ein passendes Modell

| Aufgabe | Was das Modell zum Workflow beiträgt |
| --- | --- |
| **Planning** | Entwirft aus Issue und Projektkontext einen Plan mit erlaubtem Änderungsumfang und prüfbaren Kriterien. Für die Umsetzung gilt die Freigaberegel des Workflowprofils. |
| **Implementation** | Schlägt dem Referenz-Worker konkrete Codeänderungen vor. Der Worker prüft und verarbeitet die Patches in seinem Git-Arbeitsbereich. |
| **Review** | Beurteilt die vollständige Änderung für den vorgelegten Code-Stand. S.A.M.U.E.L. prüft, ob das strukturierte Urteil zum geprüften Stand passt. |
| **Healing** | Unterstützt einen begrenzten Reparaturversuch, wenn ein dafür geeignetes Kriterium fehlgeschlagen ist. Der neue Kandidat durchläuft die Prüfungen erneut. |

### Cloudanbieter und lokale Endpunkte

**Anbieter und Modell-ID.** Für OpenAI, Anthropic, DeepSeek und Gemini gibt es direkte Anschlüsse. OpenRouter vermittelt als Gateway Modelle verschiedener Anbieter. Cloudzugänge benötigen passende Zugangsdaten und Zugriff auf das gewählte Modell. Ollama und LM Studio stellen lokale Endpunkte bereit. Der Dienst muss aus der S.A.M.U.E.L.-Laufzeit erreichbar sein und das angeforderte Modell bedienen können.

### Modellkennung frei wählen

Die **Modell-ID ist frei eingebbar**. Katalogvorschläge erleichtern die Suche. Auch eine dem Katalog unbekannte ID lässt sich speichern. Ein aktiver Verbindungstest oder Self-Check kann die eingerichtete Route erproben. Ob sie für einen konkreten Workflow eine verwertbare Antwort geliefert hat, zeigt der betreffende Aufruf.

### Modellanfragen über Dateien austauschen

**Manuelle Dateibrücke.** Für einen Ablauf ohne direkten Anbieterzugriff kann S.A.M.U.E.L. die Anfrage in eine Datei schreiben. Ein Mensch oder externes Werkzeug stellt die zugehörige Antwortdatei im erwarteten Format bereit. Der Worker wartet bis zur konfigurierten Frist und verarbeitet die Antwort für die jeweilige Aufgabe. Planfreigaben und manuelle Akzeptanzentscheidungen erfolgen weiterhin über ihre eigenen Freigabewege.

#### Die Dateibrücke im Betrieb prüfen

1. **Manuell** wählen. `manual` benötigt weder Modell-ID noch Cloud-Schlüssel. `model_status=not_required` ist dafür der erwartete Zustand. Eine erfolgreiche Prüfung mit `fs ok` bestätigt den Dateizugang. Ob die Antwort für einen echten Auftrag ausreicht, bleibt bis zur Verarbeitung offen.
2. Am Dienst das konfigurierte Verzeichnis `llm.manual.data_dir` prüfen. Die Voreinstellung des Adapters lautet `data/manual_llm`. Bei Docker auf die wirksame Einbindung achten. `data_dir missing` oder `data_dir not writable` vom Betreiber im Kontext des Dienstkontos klären lassen. Keine allgemeinen Schreibrechte erteilen.
3. Der Adapter schreibt `req_<id>.json` mit Kennung, Zeitpunkt, Systemvorgabe und Nachrichten. Die gleichnamige `.pid`-Begleitdatei gehört dem Prozess. Die Anfrage kann Projektinhalte enthalten. Nur an berechtigte Empfänger weitergeben.
4. Zum selben Auftrag ein vollständiges JSON-Objekt in UTF-8 als `resp_<id>.json` im selben Verzeichnis bereitstellen. Zuerst eine temporäre Datei schreiben und dann im selben Verzeichnis umbenennen. Die unveränderte Kennung im Dateinamen bindet die Übergabe. Das Feld `text` muss den für die jeweilige Aufgabe erwarteten Inhalt tragen. `input_tokens` und `output_tokens` nur mit tatsächlich bekannten, ganzzahligen, nicht negativen Verbrauchswerten angeben.
5. Die Standardwerte der Adaptererzeugung sind eine Sekunde Abfrageabstand und 3.600 Sekunden Wartezeit. Eine Aufgabenroute kann die Zeit überschreiben. Bei „Keine Antwort in …“ Namen, Verzeichnis, Berechtigung und aktiven Auftrag prüfen. Bei „nicht vollständig oder parsbar“ zusätzlich UTF-8 und die JSON-Objektform kontrollieren. Nach Fristablauf keine alte Antwort als Antwort auf eine neue Anfrage verwenden.
6. Bei angenommener Datei entfernt der Adapter die Anfrage- und Antwortdatei. Prüfe danach das tatsächliche Ergebnis der Aufgabe. Ein gelesener Antworttext erteilt keine Planfreigabe. Ein fehlender Verbrauchsnachweis kann Budget gebunden lassen.

[Modellbetrieb](../operations/modellbetrieb.md) · [Fehlerbericht](../operations/debug.md) · [Freigaben](../workflows/plan-approval.md)

## Welche Route beim Aufruf gilt

Der Betreiber legt einen **Standardanbieter**, ausdrückliche Zuordnungen pro Aufgabe und bei Bedarf ein **Zeitfenster** fest. Beim Aufruf hat ein aktives, gültiges Aufgabenzeitfenster Vorrang. Außerhalb des Fensters gelten die Aufgabeneinstellungen und danach die jeweiligen Standardwerte. Ein Wechsel des Standardanbieters lässt ausdrücklich zugewiesene Aufgabenrouten bestehen. Bei der Fehlersuche zeigt das Dashboard den gespeicherten und den im Prozess wirksamen Standard getrennt an. Ein beim Start über die Umgebung gesetzter Anbieter kann den Dateistandard übersteuern. Zeitfenster richten sich nach der lokalen Uhrzeit des Dienstes, können über Mitternacht reichen und sind bei Auslieferung inaktiv.

### Ersatzrouten und vorübergehende Störungen

Für Störungen gibt es drei unterschiedliche Mechanismen:

- **Wiederholen.** Nach einem geeigneten vorübergehenden Transport- oder Anbieterfehler kann S.A.M.U.E.L. dieselbe Route erneut versuchen. Dadurch entsteht ein weiterer Modellaufruf innerhalb derselben fachlichen Aufgabe.
- **Ersatzanbieter verwenden.** Scheitert die Primärroute, kann die konfigurierte, geordnete Liste der Ersatzanbieter zum Einsatz kommen. Diese Liste gilt übergreifend. Der erfolgreiche Primäraufruf beendet die Anfrage. Ein erschöpftes Auftragsbudget beendet auch den Ersatzweg.
- **Gestörten Anbieter vorübergehend sperren.** Ein *Circuit Breaker* unterbricht nach wiederholten Fehlern weitere Versuche beim betroffenen Anbieter. Nach der Wartezeit kann die Route wieder erprobt werden. Preise und Qualitätsscores lösen diese Sperre oder einen Anbieterwechsel nicht aus.

<details>
<summary>Produktaufnahme ansehen · Dashboardansicht der konfigurierten Aufgabenrouten mit Anbieter, Modell, Ausgabelimit und aufgabenbezogenem Benchmark</summary>

![Dashboardansicht der konfigurierten Aufgabenrouten mit Anbieter, Modell, Ausgabelimit und aufgabenbezogenem Benchmark](../../../docs/images/product-captures/llm-task-routes-a29.png)

*Reale Dashboardaufnahme einer früheren Installation. Für Planung und Umsetzung ist dasselbe Modell eingetragen. Die Aufgaben haben unterschiedliche Ausgabelimits und verwenden unterschiedliche Benchmarkwerte. Die Tabelle zeigt die eingerichteten Routen. Ein tatsächlich ausgeführter Modellaufruf ist hieraus nicht ablesbar. Die sichtbare Zeile `evaluation` hat keinen produktiven Modellaufruf.* [Herkunft und Einordnung der Aufnahme](../operations/quellen/dashboard.md#status-llm-und-beobachtung-in-den-aufnahmen)

</details>

## Prompts anpassen und aktivieren

Der **Systemprompt** gibt dem Modell Arbeitsanweisungen für seine Aufgabe. Betreiber können beispielsweise im Review eine Begründung für einen Befund verlangen oder den Planer auf projektspezifische Begriffe hinweisen. Der jeweilige Handler ergänzt zur Laufzeit den Auftragskontext und die Vorgaben für die Antwort. Er prüft weiterhin das vereinbarte Format und die Bindung an den Auftrag. Eine eigene Formulierung erweitert weder den erlaubten Änderungsspielraum noch die Freigaberechte.

### Modellrouten und Prompts gemeinsam aktivieren

1. **Konfiguration bearbeiten.** Für die einzelne Aufgabenroute im laufenden Dashboard unter **Settings → LLM Task Configuration** direkt **edit** wählen und speichern. Prompts bearbeitet der Admin. Die folgenden Entwurfsschritte gelten für eine ausdrücklich geöffnete Bearbeitung, etwa wenn im Setup während der Hostwartung **Konfiguration bearbeiten** angeboten wird.
2. **Aufgabe und Prompt auswählen.** Im Taskeditor lassen sich Anbieter, Modell-ID und Arbeitsanweisung zuweisen. Für einen Prompt sind eine allgemeine Fassung sowie Varianten je Anbieter oder Modell möglich. S.A.M.U.E.L. sucht zuerst eine lesbare Modellvariante, dann eine Anbietervariante und schließlich den allgemeinen Betreiberprompt. Fehlt eine passende eigene Fassung, verwendet es den mitgelieferten Pakettext. Das Entfernen einer Variante gibt die nächstniedrigere Fassung frei.
3. **Entwurf prüfen.** Speichern hält die Änderungen zunächst im gemeinsamen Entwurf fest. Die Vorschau zeigt für Aufgaben-, Zeitfenster- und Ersatzrouten die wirksame Promptquelle, ihre Prüfsumme und die Einordnung als Referenz- oder eigene Konfiguration. Damit lässt sich vorab erkennen, welche Routen eine gemeinsam verwendete Datei betrifft.
4. **Ausdrücklich aktivieren.** Im Entwurf aktiviert **Übernehmen und Betrieb fortsetzen** Routen und Prompts gemeinsam. Während einer Hostwartung heißt die Aktion **Übernehmen (Setup bleibt aktiv)**. Der Betreiber kann den Entwurf auch verwerfen. Nach einem Abbruch lässt sich der vorherige Stand über den vorgesehenen Wiederherstellungsweg zurückholen.

## Verbrauch, Kosten und Qualität beurteilen

Nach einem Lauf kann der Betreiber die eigene Modellwahl überprüfen. Dazu liest er zuerst die Aufgabe und den tatsächlich gemeldeten Anbieter und Modellnamen. Danach betrachtet er die zugehörigen Verbrauchsdaten. Ein Vergleich aus dem Modellkatalog beantwortet eine andere Frage, nämlich welche Alternative sich für einen künftigen Versuch lohnen könnte.

**Wie viel darf ein Aufruf verbrauchen?** Das Ausgabelimit begrenzt die sichtbare Antwort eines einzelnen Modellaufrufs. Eine abgeschnittene Antwort kann für die Aufgabe unbrauchbar sein. Für erkannte Reasoning-Modelle kann zusätzlich eine ausdrücklich konfigurierte Reserve über OpenRouter übergeben werden. Weitere Aufrufparameter wie Timeout und Temperatur lassen sich je Aufgabe einstellen.

**Wie viel bleibt für den Auftrag?** Ein separates Tokenbudget begrenzt den kumulierten Verbrauch des Workflows. Vor einem Versuch reserviert S.A.M.U.E.L. Kontingent, auch für Wiederholungen und Ersatzaufrufe. Meldet ein Anbieter keinen verlässlichen Verbrauch, kann die Reservierung gebunden bleiben. In **LLM & Kosten** sieht der Betreiber die verfügbaren Aufruf- und Verbrauchsdaten. Die angezeigten Geldbeträge sind Schätzungen auf Grundlage der verfügbaren Preise.

### Warum zählt meine Reserve nicht zum angezeigten Limit?

In **LLM & Kosten** die betroffene Aufgabenroute, Anbieter und Modell-ID prüfen. `content_max_tokens` ist der Inhaltsanteil. Eine gespeicherte `reasoning_reserve` wird nur im begleiteten OpenRouter-Pfad für ein erkanntes Reasoning-Modell explizit hinzugerechnet. `effective_max_tokens` zeigt das wirksame Limit. Beispiel mit 4.096 für Inhalt und 8.192 gespeicherter Reserve:

| Anzeige | Was für den Aufruf gilt | Nächster Schritt |
| --- | --- | --- |
| Reserve wird nicht angewendet | Bei `unsupported_provider` oder `not_reasoning` bleiben im Beispiel 4.096. | Anbieter und Modellerkennung kontrollieren. Bei `refresh_required` **Modelldaten aktualisieren** wählen. |
| explizit 8.192 · Gesamt 12.288 | Im Modus `explicit_max_tokens` wird die Reserve berücksichtigt. | Bei `exceeds_model_limit` Aufgabe und Modellgrenze abgleichen. Eine eingestellte Grenze garantiert keine Antwort dieser Länge. |
| Provider-Default · 0 ist nicht „aus“ | Bei null Reserve gilt die Standardeinstellung innerhalb des Budgets. | Nur bei tatsächlichem Bedarf ändern. Verbrauch am nächsten zulässigen Aufruf prüfen. |
| Ausgabe abgeschnitten | Die Modellantwort kann unvollständig sein. | Aufgabe, effektives Limit und Abbruchgrund prüfen. Bei fehlender Änderung den Kandidaten lesen, bevor erneut Arbeit ausgelöst wird. |

Das lokale Budget des gesamten Workflows wird getrennt überwacht. Bei `LLMBudgetBlocked` den [Budgetbefund](../workflows/stopp.md#modell) nachlesen.

### Beobachtete Qualität und externe Vergleichsdaten

**Wie schlägt sich eine Route im eigenen Projekt?** **LLM Quality** fasst zuordenbare Gate- und Anbieterbeobachtungen nach Aufgabe, Anbieter und Modell zusammen. Aufrufe ohne passenden Bezug bleiben gesondert sichtbar. Die Qualitätsbewertung nutzt vorhandene Ergebnisse und benötigt dafür keinen weiteren Modellaufruf.

**Was sagt der externe Vergleich?** Unter **LLM & Kosten** aktualisiert der Betreiber den öffentlichen Modellkatalog ohne API-Key. Die getrennte Schaltfläche **Benchmarkdaten aktualisieren** benötigt einen kostenlosen OpenRouter-Key. Für Umsetzung und Healing verwendet der Vergleich einen Coding-Kennwert, für Planung und Review einen allgemeinen Intelligence-Kennwert. Aufgabenbezogene Schwellen und vergleichbare Preise können auf eine günstigere Alternative hinweisen. Quellenstand und Alter sind dabei relevant. Fehlende Kennwerte erscheinen als `no_data`. Weder ein Benchmark noch eine gute Serie eigener Beobachtungen ändert die Route automatisch oder berechtigt zum Merge.

## Praxisbeispiel: Drei Modelle für einen Auftrag

**Illustratives Szenario.** Ein Team möchte bei einem Bibliothekswechsel die Kompatibilität mit alten Konfigurationsdateien bewahren. Es richtet ein Cloudmodell für die Planung, ein lokales Modell über Ollama für die Umsetzung und ein drittes Modell über OpenRouter für das Review ein. Einen weiteren erreichbaren Cloudanbieter trägt es in die geordnete Ersatzliste ein.

Vor dem Auftrag ergänzt die Betreiberin den Reviewprompt um einen Hinweis auf den Regressionstest mit einer Bestandsdatei. In der Vorschau prüft sie auch die Promptquelle für die Ersatzroute. Erst mit **Übernehmen und Betrieb fortsetzen** tritt der Entwurf in Kraft. Beim späteren Review ist die Primärroute vorübergehend nicht erreichbar. Bleiben die zulässigen Wiederholungen erfolglos und steht Budget zur Verfügung, kann S.A.M.U.E.L. den konfigurierten Ersatzanbieter aufrufen.

**Was ist hinterher prüfbar?** Bei der Planung bindet S.A.M.U.E.L. die vorbereiteten Routen und Promptfassungen an den Lauf. Ein vorgesehener Ersatz ist innerhalb dieser Bindung zulässig. Passt die geladene Konfiguration nach einem Neustart nicht mehr dazu, kann der nächste Modellaufruf blockieren.

Die Aufrufdaten unterscheiden Aufgabe, verwendeten Anbieter und Modellkennung. Für die Herkunft der Kennung ist wichtig, ob sie aus der Anfrage oder der Antwort stammt. Der Wechsel auf die Ersatzroute ist als Ereignis nachvollziehbar. Erfolgreiche Aufrufe erscheinen in den Aufrufdaten, fehlgeschlagene Aufrufe hinterlassen einen Fehlerbefund in der Auditspur. Für den konkreten Aufruf werden Promptquelle und Prüfsumme der zusammengesetzten Nachrichten erfasst. Der vollständige Prompttext wird dafür nicht zusätzlich ins Auditprotokoll kopiert. Das Team kann so den Weg zum Review nachvollziehen. Ob die Bestandsdatei tatsächlich lesbar blieb, belegt der passende Test am geprüften Commit.

## Bedienung und technische Referenzen

- **Einrichten und prüfen.** [Freie Modelleingabe im Dashboard](../operations/quellen/dashboard.md#freie-modelleingabe-und-optionale-vorschläge) · [Anbieter einrichten und wechseln](../operations/quellen/agent-configuration-reference.md#provider-einrichten-und-gezielt-wechseln)
- **Konfiguration nachvollziehen.** [Modellrouten, Zeitfenster und Budgets](../reference/quellen/readme-technical.md#12-routing-schedules-und-budgets) · [Promptprofile, Vorschau und Laufbindung](../operations/quellen/agent-prompts-and-instructions.md#referenz-custom-und-laufbindung) · [Aktive Proben und Workflow-Nachweise](../operations/quellen/agent-configuration-reference.md#passive-diagnose-aktive-probe-und-workflowevidence)
- **Ergebnisse einordnen.** [Benchmarkdaten und Kostenhinweise](../operations/quellen/agent-configuration-reference.md#benchmark-katalog-und-anzeige-verstehen) · [Codebearbeitung durch den Referenz-Worker](reference-worker.md) · [Review und Übernahme](review-merge.md)

[Technisch vertiefen · Einen Modellanbieter einbinden und testen](../development/model-provider.md)

[Aufgabenrouten betreiben und Benchmarks aktualisieren](../operations/modellbetrieb.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#llm-routing-modellwahl-prompts-und-budgets) |
