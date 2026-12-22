# Funktionsschalter verstehen und prüfen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Funktionsschalter verstehen und prüfen**
<!-- /Pfadanzeige -->

[Meldungen von A bis Z](../reference/meldungen.md)

Ein Projekt möchte passende Pull Requests automatisch übernehmen. Ob das möglich ist, hängt von drei Dingen ab: der ausgelieferten Voreinstellung, der eingerichteten Installation und den Nachweisen für den konkreten Pull Request. An Auto-Merge lässt sich dieser Unterschied im Dashboard nachvollziehen.

## Ist eine automatische Übernahme möglich?

Im ausgelieferten Stand sind **Auto-Merge** und die **Qualifikation der Übernahme des erwarteten Commits** ausgeschaltet. Der zweite Schalter betrifft die Fähigkeit der konkreten SCM-Anbindung, beim Schreiben genau den zuvor geprüften Commit durchzusetzen. Wenn nach dem Review weiterer Code hinzukommt, wäre das alte Urteil für den neuen Stand unzureichend.

Für eine Einsatzentscheidung zählen der qualifizierte Anschluss, die Rechte des Bots, das gebundene Review und die geltenden Mergebedingungen. Für den Gitea-Pfad sind die [Bedingungen der Übernahme](../overview/review-merge.md#bedingungen-der-übernahme) beschrieben. Ob ein bestimmter Pull Request übernommen wurde, zeigt das tatsächliche SCM-Ergebnis.

## Die eigene Installation prüfen

Bei einer konkreten Mergefrage in dieser Reihenfolge lesen. Zuerst zeigt die Einstellung, ob die Funktion in der Installation überhaupt eingeschaltet ist. Danach zeigt der Pull Request, ob für **diesen** Commit alle Voraussetzungen vorliegen. Schließlich ist im Zielrepository zu sehen, ob die Übernahme tatsächlich stattgefunden hat. Diese drei Beobachtungen können zu unterschiedlichen Zeitpunkten entstehen.

1. Im Dashboard **Settings → Feature Flags** öffnen. Den gespeicherten Wert des gesuchten Schalters mit der Voreinstellung vergleichen. Im Produktionsmodus sind die Schalter für Änderungen gesperrt.
2. Bei Auto-Merge sowohl `auto_merge_pr` als auch `expected_head_merge_qualified` lesen. Eine betriebliche Qualifikation setzt einen Nachweis für die verwendete Integration voraus. Das Setzen eines Wertes erzeugt diesen Nachweis nicht.
3. Für einen konkreten Auftrag im Pull Request den aktuellen Commit, das darauf bezogene Review und die Pflichtprüfungen vergleichen. Bei einer Blockade das fehlende Ergebnis oder die fehlende Berechtigung am betroffenen Schritt untersuchen. [Einen Pull Request prüfen und abschließen](../workflows/review.md)
4. Bei einer zulässigen Änderung im Setup den zurückgemeldeten Wert kontrollieren. Bei einem Fehler setzt die Oberfläche den Schalter zurück. Wann ein gespeicherter Wert im laufenden Prozess greift, hängt von der Funktion und ihrem Start- oder Ladeweg ab.

<details>
<summary>Produktaufnahme ansehen · Dashboard mit ausgeschaltetem Auto-Merge und ausgeschalteter Expected-Head-Qualifikation</summary>

![Dashboard mit ausgeschaltetem Auto-Merge und ausgeschalteter Expected-Head-Qualifikation](../../../docs/images/product-captures/settings-feature-flags-a29.png)

*Dokumentierte Aufnahme aus dem internen Alpha-Stand a29. In der eigenen Installation sind die dort angezeigten Werte maßgeblich.*

</details>

## Drei typische Betreiberfragen

| Frage | Welche Einstellung ist relevant? | Wo zeigt sich die Wirkung? |
| --- | --- | --- |
| Darf der Worker Code mit einem Sprachmodell bearbeiten? | `auto_implement_llm` steuert den LLM-Bearbeitungspfad. | Im Umsetzungsschritt eines passenden Auftrags lassen sich Kandidat und Modellbeteiligung untersuchen. [Referenz-Worker und Codekontext](../overview/reference-worker.md) |
| Kann ein fehlgeschlagenes Kriterium nochmals bearbeitet werden? | `healing` erlaubt den Reparaturversuch bei einem geeigneten Fehler und einem passenden Workflow. | Die Workflowansicht zeigt, ob ein Versuch ausgeführt wurde und wie die anschließende Prüfung ausfiel. [Healing und Wiederanlauf](../overview/recovery.md) |
| Wo wird die Zuordnung einer Änderung zum Sprachmodell eingestellt? | `llm_attribution` wird in der Compliance-Ansicht verwaltet. Dort stehen auch die für diese Einstellung geltenden Einschränkungen. | Für die Zuordnung den konkreten Lauf und die vorhandenen Herkunftsangaben prüfen. [Herkunft und Aufbewahrung prüfen](privacy.md) |

Zum Nachschlagen führt die [Tabelle aller 16 ausgelieferten Schalter](../reference/feature-defaults.md) die technischen Namen und Voreinstellungen zusammen.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#funktionsschalter-verstehen-und-prüfen) |
