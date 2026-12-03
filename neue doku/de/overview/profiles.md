# Workflowprofile und Auftragsauswahl

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Workflowprofile und Auftragsauswahl**
<!-- /Pfadanzeige -->

Im fiktiven Zahlungsbeispiel möchte das Team selbst entscheiden, wann die Umsetzung beginnt. Dafür startet es das Issue einzeln und wählt das Standardprofil. Für eine ganze Reihe geeigneter Issues kann Watch dagegen die Auswahl übernehmen. Die Auswahl des nächsten Issues und die Freigabe seines Plans sind zwei getrennte Entscheidungen.

## Übergänge der Workflowprofile

| Wann beginnt die Umsetzung? | Profile |
| --- | --- |
| Eine berechtigte Person gibt den Plan frei. | `standard`, `watch`, `chat`, `self` |
| Ein eindeutiger, validierter Plan kann automatisch weiterlaufen. Fließt eine Klärungsantwort ein, ist eine menschliche Planfreigabe erforderlich. | `autonomous`, `night`, `patch` |

Das Profil wirkt auch nach der Umsetzung. Nur `standard` und `autonomous` stoßen nach der PR-Erstellung automatisch das Produktreview an.

## Auswahl und Automatisierung

Watch wählt geeignete Issues nach den geltenden Regeln aus und bearbeitet sie nacheinander. Für `night` begrenzt zusätzlich das Risiko, welche Aufträge infrage kommen. Wer lediglich nachts ein anderes Modell verwenden möchte, konfiguriert dafür ein [Zeitfenster der Modellroute](../operations/modellbetrieb.md).

[Workflowprofile und Übergänge](../reference/quellen/readme-technical.md#vordefinierte-workflows)

## Einzellauf oder Beobachtung

Bei einem Einzelstart kennt das Team die Issue-Nummer und kann die Rückfrage oder den Plan dort erwarten. Bei Watch muss es zusätzlich prüfen, ob dieses Issue überhaupt ausgewählt wurde. Ein Issue kann also warten, bevor der Planer es zum ersten Mal liest. Ist der Plan schon veröffentlicht, liegt die nächste Entscheidung gegebenenfalls bei der Person, die ihn freigeben darf.

Für einen ersten Auftrag ist ein gezielter Einzelstart gut zu verfolgen. Bei Watch entscheidet die Auswahlregel über jedes weitere Issue. Ein gescheiterter Versuch bleibt erkennbar; ein zurückgebliebenes Startlabel allein darf ihn nicht wiederbeleben.

## Anwendung und Referenz

[Einzellauf, Watch und Profilwahl](../workflows/run.md) · [Funktionsübersicht](features.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#workflowprofile-und-auftragsauswahl) |
