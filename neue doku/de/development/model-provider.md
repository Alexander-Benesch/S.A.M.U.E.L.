# Einen Modellanbieter einbinden und testen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Einen Modellanbieter einbinden und testen**
<!-- /Pfadanzeige -->

Ein Team benötigt diesen Entwicklungsweg, wenn ein zusätzlicher Modellanbieter ein eigenes Übertragungsprotokoll oder eine andere Antwortverarbeitung verlangt. Für eine neue Modell-ID an einem bereits unterstützten Anschluss genügt die [Modellkonfiguration](../operations/configuration.md). Die folgenden Schritte setzen einen [eingerichteten Entwicklungscheckout](contributing.md) voraus.

## Adapter implementieren und prüfen

1. Im eingerichteten Entwicklungscheckout den internen Port `ILLMProvider` umsetzen. `complete(messages, **kwargs)` erhält die Nachrichten und liefert eine `LLMResponse`. Text, tatsächlich gemeldetes Modell und Nutzungsdaten aus der Anbieterantwort übernehmen. Fehlen belastbare Tokenzähler, dies mit `usage_reported=False` kennzeichnen. Für die Kontextplanung außerdem `estimate_tokens(text)` und `context_window` implementieren.
2. In `create_llm_adapter` die Anbieterkennung mit dem Adapter verbinden. In derselben Factory die Modellauflösung und Bereitschaftsanzeige prüfen. Für einen Schlüssel den vorgesehenen Secrets-Provider verwenden. Die gemeinsame Aufrufkette übernimmt Routing, Budgetierung und Herkunftserfassung. Ein direkt im Worker aufgerufener HTTP-Client würde diese Verarbeitung umgehen.
3. Für eine bestehende Aufgabe Anbieter und Modell als Route auswählen. Die Vorschau der wirksamen Modell- und Promptkonfiguration mit der erwarteten Aufgabe vergleichen. Neue Aufgabenarten erfordern eine Änderung der Verbraucher und des Routers im Produkt. Für eigene Arbeitsanweisungen zu vorhandenen Aufgaben genügt die [Modell- und Promptkonfiguration](../operations/configuration.md).
4. Die Adapter- und Factory-Tests im eingerichteten Checkout ausführen. Für Änderungen an Zeitfenstern und Promptauflösung zusätzlich die folgenden Tests verwenden. Die Konfiguration lässt sich vor dem Aufruf prüfen. Die tatsächliche Modellbeteiligung ergibt sich erst aus dem ausgeführten Aufruf.

```bash
.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_adapters.py samuel/adapters/llm/tests/test_factory.py
.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_scheduled_routing.py samuel/adapters/llm/tests/test_prompts.py
```

## Eine unterbrochene Modellantwort erkennen

Ein lokaler Server kann bereits Text geliefert haben, wenn die Generierung abbricht. Beim Ollama-Anschluss ruft `complete` den Endpunkt `/api/generate` mit `stream=False` auf. Die Factory erzeugt für `ollama` den `OllamaAdapter`. Dieser liest den Text aus `response` und erkennt das ausdrückliche Signal `done=False`. Das folgende Beispiel verwendet den echten Adapter und ersetzt nur den HTTP-Transport durch zwei feste Antworten. Es läuft im eingerichteten Entwicklungscheckout ohne Modellzugang.

```python
from unittest.mock import patch

import pytest
from samuel.adapters.llm.ollama import OllamaAdapter
from samuel.core.errors import ProviderUnavailable

adapter = OllamaAdapter(model="llama3")
messages = [{"role": "user", "content": "Welche Dateien sind betroffen?"}]
reply = {
    "response": "app.py",
    "model": "llama3",
    "done": True,
    "prompt_eval_count": 10,
    "eval_count": 5,
}
transport = "samuel.adapters.llm.ollama.http_post"

with patch(transport, return_value=reply):
    result = adapter.complete(messages)
    assert (result.text, result.model_used) == ("app.py", "llama3")
    assert result.usage_reported and (result.input_tokens, result.output_tokens) == (10, 5)

with patch(transport, return_value={**reply, "done": False}):
    with pytest.raises(ProviderUnavailable) as error:
        adapter.complete(messages)
    assert error.value.code == "incomplete_response"
```

Damit kann der Aufrufer zwischen verwertbarem Text und einer abgebrochenen Generierung entscheiden. Fehlen die Verbrauchszähler, kennzeichnet der Adapter den Verbrauch als ungemeldet. Meldet der Server keine Modellkennung, verwendet dieser Adapter seine konfigurierte Kennung als Rückfallwert. Die Regressionstests prüfen zusätzlich leere Antworten und die begrenzte Fehlerausgabe:

```bash
.venv/bin/python -m pytest -q samuel/adapters/llm/tests/test_adapters.py::TestOllamaAdapter
```

## Ergebnis im Workflow prüfen

Ein bestandener Factory-Test zeigt, dass die konfigurierte Anbieterkennung zum vorgesehenen Adapter führt. Im ausgeführten Testworkflow anschließend Aufgabe, gewählte Route und gemeldetes Modell vergleichen. Bei einem Ersatzaufruf ist die tatsächlich verwendete Route maßgeblich. Die Herkunft des Aufrufs belegt die Modellbeteiligung. Über die fachliche Annahme der Änderung entscheiden weiterhin die dafür vorgesehenen Prüfungen und Freigaben.

## Vertrag und Implementierung nachschlagen

| Frage | Zuständige Stelle |
| --- | --- |
| Welche Methoden muss der Adapter implementieren? | [Methoden von ILLMProvider](../reference/adapter-ports.md#modellantworten) |
| Welche Angaben gehören in eine Antwort? | [Felder und Verbrauchsangaben der LLMResponse](../reference/adapter-ports.md#modellantworten) |
| Wie wird der Adapter ausgewählt? | Factory für Modellanbieter (`samuel/adapters/llm/factory.py`) |
| Wie wirken Modellroute und Prompt zusammen? | [LLM-Routing im Workflow](../overview/llm-routing.md) und [Konfigurationsquellen und Vorrangregeln](../reference/configuration.md) |

[Modulanbindung, Methoden und Argumente der Modellanbieter](module/modell.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#einen-modellanbieter-einbinden-und-testen) |
