# Eine Änderung vom Ergebnis bis zum Auftrag prüfen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Prüfungen und Nachweise](index.md) → **Eine Änderung vom Ergebnis bis zum Auftrag prüfen**
<!-- /Pfadanzeige -->

Liegt ein übernommener Pull Request vor, beginnt die Prüfung im Zielrepository. Welcher Commit wurde dort übernommen, und welcher Stand lag Review und CI tatsächlich vor? Von diesen beiden Git-Ständen führt der Weg zurück zum Issue und zur freigegebenen Planfassung. Bei einem blockierten Auftrag beginnt er beim letzten dokumentierten Kandidaten oder, wenn noch kein Code entstanden ist, beim Plan.

## Die Bindung rekonstruieren

1. **Beim Git-Stand beginnen.** Im Zielrepository den Pull Request und, nach einer Übernahme, den Mergecommit öffnen. Die vollständigen Kennungen von Ausgangsfassung und geprüftem Kandidaten lesen. Der Vergleich dieser Fassungen zeigt die betroffenen Dateien.
2. **Den Auftrag wiederfinden.** Vom Pull Request zum Issue gehen. Welche Planfassung hat die berechtigte Person freigegeben? Vertragskennung, erlaubte Dateien und erforderliche Kriterien festhalten. Wurde der Plan ersetzt, gilt für den neuen Versuch die neue Fassung.
3. **Die Prüfungen zuordnen.** Für jedes Pflichtkriterium nachsehen, welcher Prüfer welches Ergebnis gemeldet hat. Vertrag und Commit müssen zum Auftrag passen. Bei einer manuellen Abnahme den ursprünglichen Kommentar, die handelnde Person und den Zeitpunkt hinzunehmen.
4. **Die CI im Original lesen.** Repository, Jobstatus und Commit des externen Laufs vergleichen. Ein erfolgreicher Job belegt die dort ausgeführten Prüfungen. Welche davon ein Pflichtkriterium trägt, bestimmen die für diesen Auftrag geltenden Regeln.
5. **Die Übernahme erklären.** Das Produktreview muss sich auf den tatsächlich vorgelegten PR-Head beziehen. In Gitea oder GitHub die nativen Pflichtchecks und die Mergeentscheidung für diesen Stand nachlesen. Kam später ein Commit hinzu, bleibt ein früheres Review ein Beleg für die frühere Fassung.

**Wenn der Pull Request fehlt.** Im Abschlusskommentar des Issues Versuch, Vertrag, Kandidat und terminales Ereignis ablesen. Im Audit die zugehörigen Kriterienergebnisse sowie den ersten blockierenden Gatebefund suchen. Beispielsweise kann ein bestandener TEST neben `missing_evidence` für die Vertragsfreigabe stehen. Als Ergebnis die belegte Prüfung und die offene Entscheidung getrennt festhalten. Für einen übernommenen PR zusätzlich den tatsächlichen Mergecommit im SCM erfassen.

## Prüfprotokoll zum Ranglistenlauf

Ausgangspunkt ist der Mergecommit `2b10ee98d52c9de03fcd296723e64e1ec6b2b1f5` im getrennten Gitea-Testrepository. Für die Frage „Warum wurde diese Änderung übernommen?“ lässt sich der dokumentierte a39-Lauf rückwärts lesen.

| Prüffrage | Fundstelle und Befund |
| --- | --- |
| Was gelangte in den Zielbranch? | Bei PR #3 stimmen die zurückgelesenen Mergeeltern in Gitea mit dem signierten Ereignis `PRMerged` überein. Der berechtigte Runtime-Bot stellte die Anfrage. |
| Welcher Code wurde geprüft? | Der Kandidat war `cdce086bb17cb41d2ea2ec4e876dcaa41656918d`. CI-Lauf #1631 prüfte diesen Head. Der strukturierte Produktreview bezog sich auf seinen Diff. Bei einem weiteren Push wäre die Zuordnung für den neuen Stand erneut zu prüfen. |
| Welche Entscheidung trugen die Kriterien? | Der Lauf weist fünf erfüllte Kriterien und 13 bestandene Pflichtprüfungen aus. Kommentar #51463 bestätigt das manuelle Kriterium für den Kandidaten und denselben Vertrag. Die HTML-Ausgabe wurde mit der Ausgangsfassung verglichen, das neue Feld in der JSON-Antwort geprüft. |
| Wer durfte die Umsetzung beginnen lassen? | Issue #1 → Plankommentar #51418 → authentisierte Freigabe #51448. Der Vertragswert lautet `sha256:466d909711a133a1911576e390084ae11ee3ddfb6a7e5846a08c8d24520b7173`. So lassen sich Planfreigabe und spätere fachliche Abnahme auseinanderhalten. |
| Welches Modell antwortete? | Für die Planung war `deepseek-chat` konfiguriert. Der signierte Planungsabschluss und der zugeordnete Verbrauch nennen `deepseek-flash` mit 7.615 Eingabe- und 857 Ausgabetokens. Die Implementierung hat einen eigenen Aufrufnachweis. |

**Prüfergebnis.** Auftrag, menschliche Entscheidungen, CI, Review und tatsächlicher Merge lassen sich für diesen Stand verbinden. Das Issue blieb formal offen. Für den Abschluss sind hier der native Merge und seine Rückbestätigung maßgeblich. Ein separater Versuch mit roter Pflicht-CI betraf PR #2 und endete mit abgelehnter Mergeanfrage. Die Ereignis- und Kommentarkennungen stehen im Repository unter `docs/status/CURRENT_PRODUCT_STATUS.md` im Abschnitt zum Testrelease a39. [Produktnachweis für beide Versuche](../overview/quellen/current-product-status.md#alpha-testrelease-v200a39) · [Ablauf aus Sicht des Teams](../getting-started/first-run.md)

## Audit und Herkunft

Die Auditspur zeigt die aufgezeichneten Ereignisse. Prüfe vor dem Start der CLI die [offenen Zwischenstände und mögliche automatische Fortsetzung](../reference/cli.md#welcher-aufruf-verändert-den-zustand). `samuel audit verify` erlaubt die Integritätsprüfung der entsprechend gesicherten Protokollkette mit ihrem ursprünglichen Schlüssel. Zum Ergebnis gehören das geprüfte Segment, die Schlüsselbindung und mögliche Schreibfehler. Ein Ersatztranskript mit anderer Herkunft gesondert behandeln.

Eine Modellkennung im Aufruf, ein Git-Trailer zur Modellbeteiligung, eine Git-Signatur und eine HMAC-Verkettung des Audits beantworten verschiedene Fragen. Eine intakte Kette belegt den Zusammenhang ihrer Einträge. Ob der externe Scanner überhaupt lief oder welcher Mensch fachlich zustimmte, braucht jeweils den passenden Nachweis. [Auditvertrag](../reference/quellen/readme-technical.md#14-audit-trail) · [Datenmodelle](../reference/state.md)

## Abnahme und Wirksamkeit

Bei einer technischen Verifikation Prüfgegenstand, Profil und Randbedingungen angeben. Ein dokumentierter Referenzlauf trägt eine Aussage für seine Kombination aus Produkt, Projekt, Modellroute, Prompt, Toolchain und Berechtigungen. Ein informativer Score und ein historischer Durchlauf sind keine Freigabe eines geänderten Betriebsstands. [Wirksamkeitsmatrix](quellen/capability-matrix.md) · [Realer Lauf und offener Umfang](../overview/status.md)

**Befund festhalten.** Im SCM den PR und den vollständigen Kandidaten- oder Mergecommit erfassen. In *Workflow* Auftrag, Plan und Kriterien lesen. Die zugehörigen menschlichen Handlungen sowie die Pflicht-CI für denselben Head im SCM nachlesen. Für jede Entscheidung Befund, Herkunft und fehlende Bindungen festhalten. So kann eine zweite Person die Aussage für denselben Code-Stand prüfen.

**Damit ist der erste Durchlauf abgeschlossen.** Das Team kann vom Ergebnis im Repository bis zum Auftrag zurückverfolgen, welcher Code geprüft wurde und wer die erforderlichen Entscheidungen getroffen hat. Für die weitere Arbeit führen [Aufträge bearbeiten](../workflows/index.md) zum nächsten Issue und [Einrichten und betreiben](../operations/index.md) zu den Aufgaben des Betreibers.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Ersten Auftrag bearbeiten](../getting-started/first-run.md) |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#eine-änderung-vom-ergebnis-bis-zum-auftrag-prüfen) |
