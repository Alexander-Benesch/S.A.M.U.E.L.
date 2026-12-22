# Erster Workflow im Profil standard

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Erste Schritte](index.md) → **Erster Workflow im Profil standard**
<!-- /Pfadanzeige -->

[Vom leeren Dockerhost bis zum geprüften Merge](pilot.md) · [Mein Auftrag steht](../workflows/stopp.md)

Die Installation läuft, das Projekt ist angebunden und seine Tests lassen sich ausführen. Jetzt begleitet das Team zum ersten Mal eine einzelne Änderung. Es arbeitet an drei Stellen. Im Issue beschreibt es den Auftrag und entscheidet über den Plan. Im Dashboard verfolgt es die Arbeit des Workers und die Prüfungen. Im Pull Request liest es später den Codeunterschied und das Ergebnis der Übernahme.

Für die ersten Schritte eignet sich eine kleine Änderung in einem Testprojekt mit bekanntem Ausgangsstand. Der fiktive Zahlungsauftrag unten zeigt, wie konkret eine Anforderung sein sollte. Anschließend lässt sich am tatsächlich ausgeführten Ranglistenauftrag vergleichen, welche Spuren ein abgeschlossener Lauf hinterlässt.

## 7. Auftrag starten und Plan prüfen

1. Im angebundenen Repository ein Issue mit gewünschtem Verhalten, erlaubten Dateien und einem konkreten Erfolgskriterium anlegen. Für den fiktiven Zahlungsauftrag die beiden erwarteten Ergebnisse nennen: Bei zwei Bestätigungen derselben Zahlung bleibt es bei einer Buchung. Bei zwei verschiedenen Zahlungen entstehen zwei Buchungen. Im eigenen Testprojekt die dazu passenden Dateien und vorhandenen Testmöglichkeiten angeben.
2. Auf dem Dockerhost zuerst `samuel doctor` aufrufen und die Befunde für dein Projekt prüfen. Ist der Name bereits belegt, verwende anstelle von `samuel` den vom Installer genannten Pfad. Die installierte CLI im Kontext der konfigurierten Instanz und des Zielprojekts verwenden. Mit Profil `standard` genau einen Einzelauftrag mit `samuel run <Issue-Nummer> --workflow standard` starten. Die Nummer durch die Issue-Nummer ersetzen.

   Beim OCI-Kit kann die installierte CLI im laufenden Produktionscontainer aufgerufen werden. Den Namen mit `sudo docker ps` prüfen und beispielsweise `sudo docker exec samuel-samuel-1 samuel run 1 --workflow standard` für Issue 1 der entsprechenden Testinstanz ausführen. Einen laufenden Einzelauftrag nicht zusätzlich über Watch disponieren. Der Einzelstart mit `samuel run` überwacht spätere Freigaben nicht. Für die Freigabe per Label muss Watch das Projekt scannen oder ein eingerichteter Webhook das Labelereignis zustellen. `samuel watch --once` durchsucht das gesamte konfigurierte Repository und kann weitere fällige Aufträge auslösen.
3. **Die Planung im Issue verfolgen.** Der Startbefehl kann bereits zurückkehren, obwohl der Auftrag noch läuft oder auf eine Entscheidung wartet. Stellt der Planer eine Rückfrage, antwortet die dafür berechtigte Person über den vorgesehenen Klärungsdialog. Im Zahlungsbeispiel ist entscheidend, woran die Anwendung zwei Meldungen zu *derselben* Zahlung erkennt.
4. **Den fertigen Plan lesen und freigeben.** Sobald der Plankommentar vorliegt, die erlaubten Dateien und die Kriterien lesen. Berücksichtigt der Plan sowohl die erneut zugestellte Bestätigung als auch die echte zweite Zahlung? Für die Freigabe per Label auf `status:plan` warten und dann als berechtigte Person `status:approved` setzen. Alternativ nach Veröffentlichung des Plans genau `/approve` oder `ok` im Issue kommentieren. Dafür muss der signaturgeprüfte Webhook eingerichtet sein.
5. **Die Annahme kontrollieren.** Unter *Workflow* die Rückmeldung für diese Planfassung lesen. Bleibt der Einzellauf stehen, den für die Instanz eingerichteten Weg für das Freigabeereignis prüfen. Nach einem Timeout im SCM zuerst nachsehen, ob das Ereignis bereits verarbeitet wurde und welcher Schritt im Dashboard steht. Den Auftrag dafür nicht erneut starten. [Freigabewege und Fehlerfälle](../workflows/plan-approval.md)

## 8. Ergebnis wiederfinden

Nach der Planfreigabe bearbeitet der Referenz-Worker die vorgesehenen Stellen in seiner Git-Arbeitskopie. Mit dem Commit auf dem Arbeitsbranch gibt es eine konkrete Fassung, gegen die S.A.M.U.E.L. den erlaubten Umfang und die vereinbarten Kriterien prüfen kann. [Von der Codeauswahl zum Patch](../overview/features.md#den-code-für-die-umsetzung-finden)

**Was wurde geprüft?** In den Workflowdetails zum Issue stehen die geänderten Dateien, Pflichtprüfungen und Kriterienergebnisse. Im Zahlungsbeispiel interessiert das Team besonders, ob beide vereinbarten Verhaltenstests für diesen Commit ausgeführt wurden. Ist ein Test als übersprungen markiert, zuerst den vorangegangenen blockierenden Befund lesen.

**Wer muss noch entscheiden?** Wenn nur `manual_pending` offen ist und der Vorgang auf Abnahme wartet, ist ein menschliches Urteil erforderlich. Bei zusätzlichem automatischem Fehler zuerst den [Gatebefund klären](../workflows/stopp.md#gate11). Das Issue nennt das Kriterium und zeigt den vollständigen Kommentar in der Form `/samuel accept … --contract … --head …`. Die berechtigte Person prüft das vereinbarte Ergebnis am bezeichneten Commit. Erst dann verwendet sie genau den ausgegebenen Kommentar im SCM.

Nach erfolgreichen Pflichtprüfungen den Pull Request öffnen. Im Profil `standard` folgt das Produktreview nach der PR-Erstellung. Die nativen CI-Checks und Rechte des Zielbranches im SCM prüfen. Bei einer zulässigen Übernahme den Mergecommit im PR mit dem dokumentierten Auftrag verbinden. Bei einer Blockade den letzten erreichten Schritt, den Kandidaten und den benannten Grund festhalten.

Ein bestandener Projekttest kann neben einem blockierenden Gate stehen. Meldet Gate 11 `missing_evidence`, Vertragskennung und Freigabenachweis der aktuellen Planfassung vergleichen. Auch ein grüner Test ersetzt diesen Nachweis nicht. [Review und Abschluss](../workflows/review.md)

**Erfolgskontrolle:** Ein abgeschlossener erster Workflow lässt sich über Issue, Planfassung, Kandidatencommit, Kriterienergebnisse, Review und tatsächliches SCM-Ergebnis verfolgen. Eine Blockade ist ein nachvollziehbarer Ausgang mit eigenem Folgeschritt. Einen tatsächlich durchgeführten Lauf und den getrennten negativen Kontrollfall dokumentiert der [Produktstatus mit dem belegten Ranglistenlauf](../overview/status.md).

## Praxisdurchlauf im Testprojekt: Die Position in der Rangliste anzeigen

Am 19. November 2026 schloss die interne Testinstallation v2.0.0a39 den Auftrag aus Issue #1 ab. Ein API-Client sollte die Platzierung eines Spielers direkt aus der Antwort lesen können. Die Reihenfolge der Rangliste und die bestehende HTML-Seite sollten erhalten bleiben.

1. **Auftrag präzisieren.** Der erste Planungsversuch stoppte: Der geplante Testpfad ließ sich aus dem Issue nicht ausreichend begründen. Der Operator präzisierte die beiden beauftragten Pfade und veranlasste im Dashboard eine Neuplanung. Das Team konnte den zulässigen Umfang so vor der Codeänderung klären.
2. **Den Plan freigeben.** Plankommentar #51418 enthielt fünf Kriterien. Mit Gitea-Ereignis #51448 gab ein berechtigter Mensch diese Fassung frei. Damit konnte der Worker beginnen.
3. **Die Änderung ansehen.** Der Worker änderte `game/web/app.py` und `tests/test_web.py`. Am Kandidaten `cdce086b…` enthielt die JSON-Antwort von `/api/leaderboard` für jeden Eintrag eine ganzzahlige `position` ab eins. Die HTML-Ausgabe blieb im Vergleich mit der Ausgangsfassung bytegenau gleich.
4. **Das Ergebnis abnehmen.** Die Tests bestanden. Ein Mensch bestätigte das manuelle Kriterium mit Kommentar #51463 für diesen Commit und den freigegebenen Vertrag. Der Lauf weist fünf erfüllte Kriterien und 13 bestandene Pflichtprüfungen aus.
5. **Den Abschluss im SCM prüfen.** PR #3 enthielt den geprüften Kandidaten. Der Produktreview bezog sich auf dessen Diff, der Gitea-CI-Lauf #1631 auf denselben Head. Der berechtigte Runtime-Bot stellte die Mergeanfrage. Gitea übernahm den Stand als `2b10ee98…`. Im formal offenen Issue zeigte `status:done` den Workflowabschluss an.

### Wo sind Auftrag und Entscheidung in Gitea sichtbar?

Die folgenden **Bedienbeispiele aus anderen dokumentierten Vorgängen** zeigen, wo diese Informationen stehen. Die Kennungen des Ranglistenlaufs oben lassen sich im [Prüfprotokoll vom Merge zurück zum Auftrag](../assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf) verfolgen.

<details>
<summary>Produktaufnahme ansehen · Gitea-Issue mit Anforderung und begrenztem Änderungsumfang</summary>

![Gitea-Issue mit Anforderung und begrenztem Änderungsumfang](../../../docs/images/product-captures/gitea-issue-request.png)

*Issue #2: Vor dem Start die erwartete Wirkung und den erlaubten Umfang im Auftrag lesen.*

</details>

<details>
<summary>Produktaufnahme ansehen · Veröffentlichter Gitea-Plan mit Dateien und sechs Kriterien</summary>

![Veröffentlichter Gitea-Plan mit Dateien und sechs Kriterien](../../../docs/images/product-captures/gitea-plan-contract.png)

*Im veröffentlichten Plan die Dateien und die einzelnen Kriterien prüfen. Der abgebildete Plan wartet auf menschliche Freigabe.*

</details>

<details>
<summary>Produktaufnahme ansehen · Gitea zeigt den übernommenen Pull Request mit Mergeakteur</summary>

![Gitea zeigt den übernommenen Pull Request mit Mergeakteur](../../../docs/images/product-captures/gitea-human-merge-header.png)

*PR #15: Der Kopf des Pull Requests nennt hier einen menschlichen Maintainer als Mergeakteur. Beim oben beschriebenen PR #3 stellte der Runtime-Bot die Anfrage.*

</details>

**Wie geht es nach dem ersten Lauf weiter?** Bei einer Blockade den letzten erreichten Schritt im Dashboard lesen und den [passenden Fehlerfall untersuchen](../operations/diagnostics.md). Ist die Änderung übernommen, führt der Leseweg unten vom Merge zurück zu den Prüfungen und Freigaben. Wer bereits einen weiteren Auftrag vorbereiten möchte, kann direkt [Issue und Workflowprofil wählen](../workflows/run.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Projekt anbinden und Betrieb starten](setup.md) | [Weiter · Ergebnis und Freigaben nachvollziehen](../assurance/evidence.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#erster-workflow-im-profil-standard) |
