# Codeänderung, Review und Merge

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Aufträge bearbeiten](index.md) → **Codeänderung, Review und Merge**
<!-- /Pfadanzeige -->

[Mein Auftrag steht](stopp.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Der Worker hat die Korrektur auf den Arbeitsbranch übertragen. Das Team prüft jetzt drei Dinge in dieser Reihenfolge: den geänderten Code, die dazugehörigen Prüfergebnisse und die Bedingungen für die Übernahme im Zielrepository.

## Kandidaten prüfen

Im Workflow den Kandidaten und im SCM die geänderten Dateien ansehen. Mit den erlaubten Pfaden und den Kriterien des freigegebenen Plans vergleichen. Beim Zahlungsauftrag sollten sich die Änderungen an der Buchungslogik und den zugehörigen Tests durch diesen Plan erklären lassen. Ein unerwarteter Pfad gehört in die Klärung des Auftrags. Die statischen Pflichtprüfungen laufen vor den Tests am Kandidaten. Wird dieser Vorlauf blockiert, bleiben nachgelagerte Prüfer als übersprungen sichtbar. [Gate-Ergebnisse lesen](../assurance/gates.md)

## Gegenprobe für geänderte Tests

Kann der Test trotz des ursprünglichen Fehlers bestehen? Vergleiche den vereinbarten Gegenstand mit der tatsächlichen Assertion. Im Beispiel einer Schaltfläche für den Standardhintergrund kann ein Texttest grün sein, obwohl der Klick wirkungslos bleibt. Ein Test, der nur den selbst gesetzten Rückgabewert einer Attrappe vergleicht, belegt die Wirkung am Produkt ebenfalls nicht. Bei einer Abweichung die konkrete Beanstandung für den geprüften Head lesen. Erst nach echter Korrektur und erneuter Prüfung das Review neu beurteilen.

## Review beurteilen

Jetzt wechselt der Blick von den einzelnen Tests zum gesamten Änderungsvorschlag. Im Zahlungsbeispiel können beide vereinbarten Tests grün sein. Im Diff lässt sich zusätzlich sehen, ob die Korrektur nur die Behandlung der Bestätigung betrifft oder auch die Buchungslogik an anderer Stelle verändert. Ein solcher Einwand gehört ins Review des vorliegenden Commits.

Den PR über den SCM-Verweis zum Issue öffnen. Stimmen Ausgangs- und Zielrevision mit den Nachweisen überein? Im strukturierten Produktreview Entscheidung und Befunde zum vollständigen Diff lesen. Bei neuen Commits erneut auf die Bindung achten. Im Standardprofil und in `autonomous` stößt die PR-Erstellung das Produktreview an. Die Projekt-CI läuft nach den Regeln des Zielrepositorys.

## Merge oder Blockade

1. Auch im SCM den Status der erforderlichen nativen Checks für den aktuellen PR-Head prüfen. Fehlende oder rote Pflicht-CI bleibt ein Übernahmehindernis.
2. Übernahme entsprechend Rechten und Branchschutz durch den berechtigten Maintainer durchführen. Der optionale Auto-Merge ist ausgeliefert deaktiviert und braucht unter anderem positives gebundenes Review, erfüllte Pflichtprüfungen und einen qualifizierten erwarteten-Head-Merge. Diese native Fähigkeit meldet der Gitea-Adapter.
3. Nach der Übernahme PR, Mergecommit und Bezug zum Kandidaten nachlesen. Bei einem ausstehenden Schritt zwischen fehlendem Review, offenem Kriterium, verweigerter SCM-Operation und roter CI unterscheiden. Ein `status:done`-Label kann allein diese Prüfung nicht ersetzen.

[Reviewvertrag und erwarteter Head](../reference/quellen/readme-technical.md#review-und-erwarteter-head)

Bei einem Abbruch [Healing, Replan oder Resume auswählen](recovery.md). Nach einem Merge kann die [Entscheidung am tatsächlichen Code-Stand geprüft werden](../assurance/evidence.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Plan prüfen und freigeben](plan-approval.md) |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#codeänderung-review-und-merge) |
