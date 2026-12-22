# LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks**
<!-- /Pfadanzeige -->

Eine Modellroute legt fest, welcher Anbieter einen Aufruf für eine Aufgabe erhält. Das Workflowprofil steuert dagegen die Arbeitsschritte eines Auftrags. Ein nächtlicher Modellwechsel lässt sich daher auch für einen normalen Auftrag einrichten.

## Aufgabenrouten einrichten

1. Als Admin unter **Einrichtung → 2. Modellanbieter verbinden** den Anbieter wählen und **Zugang prüfen und speichern** anklicken. Die Modellzuordnung je Aufgabe steht unter **Settings → LLM Task Configuration**. Planung, Umsetzung, Review und Healing können unterschiedliche Modelle verwenden. Für lokale Anbieter muss der Endpunkt aus dem Laufzeitprozess erreichbar sein. Die freie Eingabe einer Modell-ID allein bestätigt ihre Verfügbarkeit noch nicht.
2. Für jede benötigte Aufgabe Primärroute, Ersatzanbieter, Promptquelle und Antwortlimit kontrollieren. Auch die Ersatzroute braucht einen funktionierenden Anbieterzugang. Das auftragsweite Budget berücksichtigt weitere Versuche.
3. Im Leerlauf die [Aufgabenroute bearbeiten und speichern](configuration.md). **Diagnose → Modellzugänge live prüfen** zeigt für jede Aufgabe das Ergebnis. Beim nächsten Auftrag unter **LLM & Kosten** die tatsächlich gemeldete Modellbeteiligung vergleichen.

## Providerfehler und Ersatzrouten

Bricht ein Aufruf beim Anbieter ab, zuerst den Fehler am betroffenen Auftrag lesen. Bei einer Zeitüberschreitung oder einem vorübergehenden HTTP-Fehler wie 429 oder 503 kann derselbe Anbieter erneut angefragt werden. Bei 401 sind Zugang oder Berechtigung zu prüfen. Mehr Versuche beheben diesen Fehler nicht.

| Feld in `config/llm/defaults.json` | Vorgabe | Was der Betreiber damit einstellt |
| --- | ---: | --- |
| `retry.enabled` | `true` | Transportwiederholungen für geeignete Fehler einschalten. |
| `retry.max_attempts` | 3 | Höchstens drei Versuche **einschließlich Erstaufruf**. |
| `retry.base_delay_s` | 1,0 s | Erste Wartezeit. Bei der Vorgabe folgen die beiden Wiederholungen nach einer und nach zwei Sekunden. |
| `circuit_breaker.failure_threshold` | 3 | Nach drei gezählten fehlgeschlagenen Aufrufsequenzen öffnet sich die Anbietersperre. |
| `circuit_breaker.cooldown_seconds` | 120 s | Nach Ablauf kann ein Probeaufruf zeigen, ob sich der Anbieter erholt hat. |

Eine vollständig ausgeschöpfte Wiederholungssequenz zählt für die Sperre als ein Fehler. Eine Ersatzroute muss für die betreffende Aufgabe eingerichtet sein. Im betroffenen Lauf anschließend Anbieter und Modell des tatsächlich beantworteten Aufrufs vergleichen. [Modellwahl und Routing](../overview/llm-routing.md)

## Eine Zeitroute für nachts einrichten

Angenommen, die Umsetzung soll tagsüber über den üblichen Anbieter und nachts über einen lokalen Modellserver laufen. Die Planung soll ihr bisheriges Modell behalten. Dann richtet der Betreiber das Zeitfenster für die **Umsetzung** ein. Die Issue-Auswahl und die menschliche Freigabe des Plans können wie bisher weiterlaufen.

Im Aufgabenprofil die reguläre Route wählen und im Schedule Start, Ende, Anbieter und Modell für das Zeitfenster hinterlegen. **Beispiel:** Ein aktives Fenster von `22:00` bis `06:00` reicht über Mitternacht. Der Router prüft die lokale Zeit des Prozesses beim jeweiligen Aufruf. Auch die beiden Grenzzeiten liegen im Fenster. Außerhalb gilt die normale Aufgabenroute. Fehlt der Nachtadapter, verwendet der Router die Tagesroute der Aufgabe oder den Standard. Bei unerwarteter Modellwahl zuerst Aufgabe, Aktivierung, Zeitangaben und Zeitzone des Dienstes prüfen.

Das Profil `night` begrenzt dagegen unter anderem die automatische Auftragsauswahl nach Risiko. Wer die Bearbeitung von Issues ändern möchte, wählt das [Workflowprofil](../overview/profiles.md). Wer nur ein anderes Modell zu einer Uhrzeit benötigt, ändert die Aufgabenroute.

## OpenRouter-Katalog und Benchmarks aktualisieren

Im Dashboard **Modell- und Benchmarkdaten aktualisieren** wählen. Der dokumentierte CLI-Weg für die Standardinstallation lautet `samuel --config /etc/samuel/config refresh-pricing`. Der Refresh bezieht Modell- und Preisdaten sowie getrennte Benchmarkdaten. Der Benchmarkabruf verwendet den OpenRouter-Zugang. Deshalb kann die Preisliste aktuell sein, obwohl für Benchmarks Daten oder Berechtigungen fehlen.

Im Dashboard je Aufgabe Quelle, Alter und Verfügbarkeit der Kennwerte lesen. Für Umsetzung und Healing wird der Coding-Kennwert herangezogen, für Planung und Review der allgemeine Intelligence-Kennwert. `no_data` bedeutet, dass die erforderliche Vergleichszahl fehlt. Eine günstigere Alternative ist ein Hinweis. Eine andere aktive Route entsteht erst durch die entsprechende Konfiguration. Den beobachteten Verbrauch und die geschätzten Kosten im tatsächlichen Lauf separat prüfen.

[Auflösung von Modell- und Promptkonfiguration](quellen/agent-configuration-reference.md) · [Dashboard und Bedienfelder](quellen/dashboard.md#schedule-und-systemprompt)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#llm-routing-tag--und-nachtbetrieb-und-openrouter-benchmarks) |
