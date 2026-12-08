# Vom Produktreview zur Übernahme

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Vom Produktreview zur Übernahme**
<!-- /Pfadanzeige -->

Im Pull Request treffen verschiedene Entscheidungen zusammen. Das Produktreview bewertet die Änderung, die Projekt-CI meldet ihre Checks und das SCM setzt die Rechte und Schutzregeln des Zielbranches durch.

> **Im fiktiven Zahlungsauftrag** beurteilt das Review die vorgeschlagene Änderung an der Buchungslogik. Ändert das Team danach die Behandlung einer zweiten Zahlung, liegt ein neuer Commit vor. Vor der Übernahme zählt, welche Nachweise und welches Review zu diesem Stand gehören.

## Den Änderungskandidaten reviewen

Wenn die vorgeschriebenen Prüfungen die Weitergabe erlauben, kann der Referenz-Worker den Änderungsvorschlag als Pull Request in Gitea oder GitHub bereitstellen. Dort lässt sich der **Diff** lesen, also der Unterschied zwischen der Ausgangsfassung und dem vorgeschlagenen Code.

Das strukturierte Produktreview bewertet genau diesen Unterschied. Im Ergebnis gehört deshalb zum Urteil immer die Kennung des geprüften Commits, im Pull Request als **Head** bezeichnet. Damit kann ein Maintainer vor der Übernahme feststellen, ob die geprüfte und die jetzt vorliegende Fassung noch übereinstimmen.

### Projekt-CI und Branchschutz

Ein Review kann fachliche Einwände benennen, während ein Pflichtcheck im selben PR noch aussteht. Vor der Übernahme sind beide Ergebnisse für den aktuellen Head zu beurteilen. Die Projekt-CI liefert zusätzliche Ergebnisse. Das SCM setzt seine eigenen Merge- und Branchschutzregeln durch.

Ein grüner CI-Status beschreibt den gemeldeten Lauf. Der Maintainer vergleicht dessen Commit mit dem aktuellen PR-Head und prüft im SCM, welche Checks für den Zielbranch erforderlich sind.

## Bedingungen der Übernahme

Die automatische Übernahme einer Änderung ist als **Auto-Merge** vorgesehen und technisch unter bestimmten Voraussetzungen unterstützt. Sie ist standardmäßig deaktiviert und erfordert die jeweils nachgewiesenen Bedingungen für Review, Berechtigungen und SCM-Verhalten.

Beim automatischen Merge muss das SCM den erwarteten Head beim Schreibvorgang durchsetzen. Im Produkt unterstützt dies der Gitea-Adapter. Weicht der Head inzwischen ab, fehlen passende Pflichtnachweise oder fehlen die notwendigen Rechte, darf die vorbereitete Übernahme nicht erfolgen.

**Ein positiver Reviewstatus hebt die Verantwortung des SCM oder die erforderlichen menschlichen Entscheidungen nicht pauschal auf.**

[Review und erwarteter Code-Stand](../reference/quellen/readme-technical.md#review-und-erwarteter-head)

## Wenn nach dem Review ein Commit hinzukommt

Der Maintainer vergleicht den aktuellen PR-Stand mit dem geprüften Kandidaten. Ein positives Urteil über die erste Fassung trägt die zweite Fassung nicht. Beim Abschluss lässt sich am SCM prüfen, ob die Änderung tatsächlich übernommen wurde.

## Anwendung und Referenz

[Review, Blockade und Merge bearbeiten](../workflows/review.md) · [Funktionsübersicht](features.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#vom-produktreview-zur-übernahme) |
