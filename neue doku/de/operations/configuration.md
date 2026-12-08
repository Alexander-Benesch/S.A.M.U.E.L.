# Modelle, Prompts und Einstellungen ändern

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Modelle, Prompts und Einstellungen ändern**
<!-- /Pfadanzeige -->

Soll das Team für die Codebearbeitung ein anderes Modell verwenden, kann die bisherige Planungsroute bestehen bleiben. Bei der Ersteinrichtung legt der Betreiber den Modellzugang im Setup an. Für eine einzelne Änderung öffnet der Operator im Leerlauf unter **Settings** die Aufgabenzeile und speichert direkt.

## Modellzugang einrichten und prüfen

Für die Einrichtung werden die Adresse des Anbieters, die gewünschte Modellkennung und, soweit erforderlich, sein Zugangsschlüssel benötigt. Die Modellkennung gibt an, welches Modell der Anbieter aufrufen soll. Beim ersten Speichern übernehmen alle fünf Aufgaben den geprüften Zugang. Später kannst du unter **Settings → LLM Task Configuration** die Zuordnung ändern.

Im Setup einen unterstützten Cloudanbieter oder lokalen Endpunkt konfigurieren. Für OpenRouter die anbieterspezifische Modell-ID, für Ollama oder LM Studio die aus der Runtime erreichbare Adresse verwenden. Die freie Modell-ID kann von der Vorschlagsliste abweichen. Die Probe für diesen Zugang und den Self-Check der tatsächlich wirksamen Aufgabenrouten unterscheiden. [Anbieter und Voraussetzungen](../overview/llm-routing.md)

## Änderungen im laufenden Betrieb übernehmen

### Modell wechseln

Für einen Modellwechsel im laufenden Projekt die wirksame Aufgabenroute ändern. Wer nur das Standardmodell anpasst, kann beim nächsten Auftrag weiterhin das bisherige Modell sehen, wenn für die Aufgabe eine eigene Route gilt.

1. Unter **Settings → LLM Task Configuration** in der Zeile der Aufgabe **edit** wählen.
2. Modell, Anbieter und Ersatzanbieter prüfen. Als Operator sind die für das Routing eingerichteten Anbieter verfügbar. Als Admin kannst du auch anbieter- und modellspezifische Prompts bearbeiten.
3. **Speichern** übernimmt die Zuordnung im Leerlauf. Lade **Settings** neu und öffne dieselbe Aufgabenzeile erneut. Bei einer Sperre nennt die Meldung das Issue und seinen Zustand. Steht dort `PlanPosted`, wartet dessen Plan auf die vorgesehene Entscheidung im Issue. Nach Abschluss des Vorgangs erneut speichern.
4. Die wirksame Aufgabenroute kontrollieren. Unter **Diagnose** lassen sich die Modellzugänge separat prüfen.

**Budget prüfen.** Für die gewählte Aufgabe das wirksame `max_tokens` ablesen. Dieser Wert begrenzt den sichtbaren Inhalt einer Modellantwort. Für mehrere Aufrufe desselben Auftrags gilt zusätzlich `workflow_budget.token_limit` aus der LLM-Konfiguration. Bei einem Budgetstopp unter **LLM & Kosten** den bisherigen Verbrauch und die betroffene Aufgabenroute prüfen. Wiederholungen und Ersatzaufrufe beanspruchen ebenfalls Kontingent. Eine Änderung des Antwortlimits allein erhöht das kumulative Budget nicht.

Unter *Workflow* und *LLM & Kosten* beim nächsten Auftrag die verwendete Modellkennung und den Aufrufstatus mit der vorgesehenen Route vergleichen. Bei einer Abweichung [die Ursache eingrenzen](diagnostics.md).

## Andere Konfigurationsbereiche

Beim verwalteten Docker-Installer öffnest du als Admin die Einrichtung. Beim Speichern führt der Host die Wartungsschritte aus. Für eine manuell betriebene Installation beschreibt der [Wartungsweg](maintenance.md) den Wechsel. Preis- und Benchmarkdaten können im Dashboard separat aktualisiert werden. Beim Vergleich der Modelle auf das Alter der zwischengespeicherten Werte achten.

**Benachrichtigungen einrichten.** In `config/notifications.json` sind Slack, Teams und der generische Webhook bei Auslieferung deaktiviert. Für Slack oder Teams braucht der Betreiber die vom Zielsystem bereitgestellte Webhook-Adresse. Für einen eigenen Webhook prüft er URL und vorgesehene Header. Zugangsdaten zum Empfänger gehören in den geschützten Betriebsbestand. Ist beim Team keine Nachricht angekommen, die Zustellung am Empfänger prüfen. Ein protokollierter Sendeversuch allein belegt ihren Eingang noch nicht. [Konfigurationsdateien](../reference/configuration.md) · [Promptverwaltung und Operatorprofile](quellen/agent-prompts-and-instructions.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#modelle-prompts-und-einstellungen-ändern) |
