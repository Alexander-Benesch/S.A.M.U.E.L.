# Auftrag starten und Profil wählen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Aufträge bearbeiten](index.md) → **Auftrag starten und Profil wählen**
<!-- /Pfadanzeige -->

Ein Issue beschreibt ein beobachtbares Problem und den gewünschten Zustand. Je genauer die fachliche Frage und der erlaubte Änderungsumfang benannt sind, desto eher kann das Team den späteren Plan beurteilen.

## Welches Profil passt?

Für den ersten begleiteten Auftrag ist `standard` der naheliegende Einstieg. Das Team wählt ein bestimmtes Issue, liest den Plan vor der Umsetzung und erhält nach Erstellung des Pull Requests ein Produktreview. Bei regelmäßig eingehenden Issues kann die automatische Auswahl durch Watch sinnvoll sein.

Die Spalte **Scan-Risiko** betrifft die Auswahl beim Durchsuchen der Issues. Die letzte Spalte zeigt, ob das Profil nach Eröffnung des Pull Requests selbst ein Produktreview anstößt. Ein fehlender automatischer Übergang lässt die Regeln des Zielrepositorys für eine Übernahme bestehen.

| Profil | Wofür und wann die Umsetzung startet | Scan-Risiko bis | Review nach PR-Erstellung |
| --- | --- | --- | --- |
| standard | Einzelauftrag mit menschlich freigegebenem Plan bis zum strukturierten Review begleiten. | high | Ja |
| watch | Geeignete Issues beobachten, sequenziell disponieren und nach Planfreigabe umsetzen. | high | Kein solcher Übergang |
| chat | Auftrag mit menschlicher Planfreigabe und gebundenem PR-Prüfweg bearbeiten. Aus dem Profilnamen folgt keine separate Chatoberfläche. | high | Kein solcher Übergang |
| autonomous | Eindeutigen validierten Plan unbeaufsichtigt bearbeiten. Nach gebundener Klärung ist menschliche Freigabe erforderlich. | medium | Ja |
| night | Für den Scan auf geringes Risiko begrenzen. Eindeutige validierte Pläne dürfen automatisch weiterlaufen. | low | Kein solcher Übergang |
| patch | Klaren, validierten Auftrag mit begrenztem Scanrisiko automatisch umsetzen, nach Klärung auf Zustimmung warten. | medium | Kein solcher Übergang |
| self | Änderungen am Produktquellcode mit menschlicher Planfreigabe und eigenem Gate-Profil prüfen. | medium | Kein solcher Übergang |

Ein gültiger Plan mit gebundener Klärungsantwort braucht in jedem Profil die menschliche Freigabe. Die Zeitfenster des Modellroutings betreffen den Anbieteraufruf. Die Auswahlgrenze des Profils `night` betrifft die Auftragsauswahl. [Profile und Übergänge](../reference/quellen/runtime-reference.md#workflowübergänge)

## Einzelauftrag und Watch

Im Zielrepository das Issue mit Beispielen, Dateibezügen und prüfbaren Erwartungen anlegen. Beim [Zahlungsauftrag](../overview/features.md#auftrag-erfassen-und-starten) gehören die erneut zugestellte Bestätigung und die tatsächlich zweite Zahlung als getrennte Fälle in die Beschreibung.

Für den Einzelstart mit konfigurierter Projekt-CLI `samuel run <Issue-Nummer>` verwenden. Watch beobachtet geeignete Issues mit dem vorgesehenen Startlabel `ready-for-agent`. `samuel watch --once` führt einen Scan aus. Der Risikowert begrenzt die automatische Auswahl. Ein ausdrücklich gestarteter Auftrag folgt seinem eigenen Einstieg.

Watch bearbeitet jeweils einen Auftrag zur Zeit. In *Workflow* prüfen, ob tatsächlich ein neuer Versuch angelegt wurde. Offenes Issue, sichtbares Label und laufender Auftrag sind getrennte Zustände. Ein beendeter Fehlversuch braucht eine begründete Betreiberentscheidung. [Wiederanlauf](recovery.md)

## Self-Mode

Der Einsatz ist bis zur Stabilisierung zurückgestellt. Der implementierte Einzelstart für einen später freigegebenen Auftrag lautet beispielsweise `samuel --self run <Issue-Nummer>` für das ausgewählte Issue. Repository, Ausgangsbranch und freigegebenen Plan zuerst prüfen. Der lokale Qualitätsvorlauf untersucht konfigurierte Eigenschaften des Arbeitsbaums; danach gelten die Kandidatengates des eigenen Profils. Über eine Änderung am Core entscheiden Review und SCM wie bei einem anderen Kandidaten. Die Aktivierung eines neuen Produktstands erfolgt über den Betreiberweg. [Self-Mode und Voraussetzungen](../reference/quellen/readme-technical.md#11-self-mode)

Bei bereits bestehendem PR [Review und Merge prüfen](review.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Aufträge bearbeiten](index.md) | [Weiter · Plan prüfen und freigeben](plan-approval.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#auftrag-starten-und-profil-wählen) |
