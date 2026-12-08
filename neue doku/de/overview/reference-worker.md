# Referenz-Worker, AST, Skeleton und Codekontext

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Referenz-Worker, AST, Skeleton und Codekontext**
<!-- /Pfadanzeige -->

[Zur Funktionsübersicht](features.md)

## Aufgaben des Referenz-Workers

Der **Referenz-Worker** ist der mitgelieferte Codeproduzent von S.A.M.U.E.L. Er unterstützt die Planung, sucht die für einen Auftrag relevanten Stellen im Repository und setzt Änderungsvorschläge eines Sprachmodells in einem eigenen Git-Arbeitsbereich um. Sein Ergebnis ist ein **Änderungskandidat** mit einem konkreten Commit. Der Governance-Core prüft anschließend, ob dieser Stand zum Auftrag passt und die vereinbarten Kriterien erfüllt.

**Codekontext** bezeichnet die Dateien, Ausschnitte und Strukturinformationen, die das Sprachmodell für einen Auftrag erhält. Für eine kleine Änderung in einem großen Projekt braucht das Modell oft eine Funktion, ihren Aufruf und den passenden Test. Eine ganze Datei kann dafür zu viel Text enthalten, ein einzelner Suchtreffer zu wenig. Der Worker verbindet deshalb die Suche nach Namen mit einem Verzeichnis der Codestruktur und der Möglichkeit, Quelltext nachzuladen.

## Vom Auftrag zu den passenden Dateien

Ein vorhandener Bestenlistenauftrag zeigt, welche Angaben dem Worker helfen. Punkte sollen absteigend erscheinen. Bei Gleichstand entscheidet der Name, unabhängig von Groß- und Kleinschreibung. Das Issue nennt die Funktion `sort_leaderboard()`, die Datei `game/domain/board.py` und die zulässigen Testdateien.

<details>
<summary>Produktaufnahme ansehen · Gitea-Issue zur Bestenliste mit Funktionsname, erwarteter Sortierung und erlaubten Dateien</summary>

![Gitea-Issue zur Bestenliste mit Funktionsname, erwarteter Sortierung und erlaubten Dateien](../../../docs/images/product-captures/gitea-issue-request.png)

*Reale Gitea-Aufnahme des Auftrags. Sie belegt die Anforderung und ihren Umfang. Die folgenden Schritte erläutern am Beispiel, wie der Worker seine Auswahl treffen kann. Welche Ausschnitte das Modell in diesem Lauf tatsächlich erhielt, geht aus dem Bild nicht hervor.* [Herkunft des Beispiels](../workflows/quellen/readme.md#auftrag-plan-und-candidate)

</details>

1. **Vom richtigen Stand ausgehen.** Der Plan hält erlaubte Änderungen und prüfbare Kriterien fest. Vor der Umsetzung gleicht der Worker Repository, Issue und Ausgangscommit mit der Planungsgrundlage ab. Gehören Antworten auf Rückfragen zum Plan, prüft er auch deren Fassung. Abweichungen können den Lauf vor der ersten Codeänderung anhalten. Für den passenden Stand öffnet der Worker eine eigene Git-Arbeitskopie (*Worktree*).
2. **Dateien und Symbole finden.** Pfade aus Issue und Plan führen zu vorhandenen Dateien. Begriffe aus dem Auftrag liefern Texttreffer. Verwendet eine Plandatei einen Funktions- oder Klassennamen, kann der Worker Dateien mit passenden Definitionen ergänzen. Im Bestenlistenbeispiel ist der Name der Sortierfunktion ein genauerer Anhaltspunkt als das Wort „Punkte“.
3. **Die Auswahl eingrenzen.** Konfigurierte Dateitypen, Verzeichnisausschlüsse und Größenlimits bestimmen, was der Worker durchsucht. Architekturregeln können die Suche auf passende Projektbereiche beschränken. Mehrdeutige Namen und indirekte Abhängigkeiten können der Suche entgehen. Eine zum Verständnis gelesene Hilfsdatei darf nur geändert werden, wenn der vereinbarte Umfang das zulässt.

Bei großen Dateien kann das Modell über `SLICE` gezielt Zeilenbereiche nachfordern. Das Größenlimit begrenzt den übermittelten Kontext. Es erweitert den zuvor freigegebenen Änderungsumfang nicht. [Ausschnitte nachladen und Patches anwenden](#wie-aus-codekontext-eine-änderung-wird)

## Was das Skeleton über den Code verrät

Ein **abstrakter Syntaxbaum (AST)** beschreibt, wie der Quelltext einer Sprache aufgebaut ist. Für Python liest der Worker aus diesem Baum beispielsweise ab, wo eine Funktion beginnt und endet. Die für das Modell aufbereitete Übersicht heißt **Skeleton**. Im Bestenlistenbeispiel kann das Modell so zunächst den Eintrag für `sort_leaderboard()` finden und dann den Funktionskörper lesen, um die Regel für Punktgleichheit zu verstehen.

| Sprache oder Format | Was im Strukturverzeichnis sichtbar werden kann |
| --- | --- |
| **Python** | Der Python-Parser erkennt Klassen, synchrone und asynchrone Funktionen, bestimmte Variablen und deren Zeilenbereiche. Lokale Aufrufbezüge geben weitere Anhaltspunkte. Sie bilden nur einen Teil der Abhängigkeiten eines Projekts ab. |
| **JavaScript und TypeScript** | Für JS, JSX, TS und TSX ist die Strukturerkennung über einen optionalen Tree-sitter-Parser registriert. Welche Deklarationen er erkennt, hängt von der verfügbaren Grammatik ab. Ohne Parser entstehen für diese Dateien keine Skeleton-Einträge. |
| **Go und SQL** | Textmuster erkennen in Go etwa Funktionen, Methoden, Structs und Interfaces. In SQL erfassen sie unter anderem Tabellen, Views und Indizes. Die Auswertung ist auf die unterstützten Deklarationsmuster begrenzt. |
| **JSON, YAML und TOML** | Ausgewählte Schlüssel oder Abschnitte erleichtern die Orientierung in Konfigurationsdateien. Ob die Werte zum Schema der Anwendung passen, erfordert eine eigene Prüfung. |

Für Suche und Bearbeitung ist diese Unterscheidung wichtig. Ein Dateityp kann für die Textsuche oder für eine Zeilenänderung zugelassen sein, auch wenn für ihn kein eigener Strukturparser vorhanden ist. Registrierte Sprachadapter (`samuel/adapters/skeleton/registry.py`)

## Wie aus Codekontext eine Änderung wird

**Lesen und nachfragen.** Der Worker stellt dem für die Umsetzung konfigurierten Sprachmodell den Auftrag, den Plan und den ausgewählten Code bereit. Kleine relevante Plandateien können vollständig einfließen. Bei größeren Dateien erhält das Modell je nach Treffern Ausschnitte, Anfangszeilen oder ein Verzeichnis mit Signaturen. Fehlt etwa der Vergleich für punktgleiche Einträge, kann das Modell über `SLICE` einen begrenzten Zeilenbereich aus der aktuellen Arbeitskopie anfordern. Bei jedem neuen Umsetzungsauftrag baut der Worker den Ausgangskontext aus dem zugehörigen Arbeitsbereich neu auf. Innerhalb der Bearbeitungsrunden findet keine vollständige Neuindizierung statt.

Vor dem Modellaufruf prüft der Worker, ob verwertbarer Kontext vorliegt und ob die geschätzte Größe im vorgesehenen Rahmen bleibt. Schwere Mängel blockieren den Aufruf. Das gezielte Nachladen hilft, ein begrenztes Kontextfenster für die betroffenen Stellen zu verwenden. Der tatsächliche Tokenverbrauch hängt unter anderem von Dateigröße und Anzahl der Modellrunden ab. [Modellwahl, Prompts und Tokenbudgets](llm-routing.md)

**Patches anwenden.** Das Modell kann einen Zeilenbereich ersetzen, einen vorhandenen Textblock suchen und austauschen oder Dateiinhalt schreiben, etwa für einen neuen Test. Der Worker verarbeitet strukturierte Antworten oder die unterstützten Textformate. Vor dem Schreiben prüft er die Zielpfade und schützt die Git-Verwaltungsdateien. Für Python prüft er den vorgeschlagenen Dateiinhalt auf Syntax, für JSON auf gültiges JSON. Bei YAML bietet die Zeilenbearbeitung keine entsprechende Syntaxprüfung.

Passt ein Suchblock nicht mehr zum Quelltext, kann das Modell in einer begrenzten Folgerunde einen korrigierten Patch liefern. Endet die Bearbeitung ohne verwertbare Änderung oder erreicht sie ihr Limit, kann der Lauf blockieren. Bei einer insgesamt gescheiterten Patchfolge versucht der Worker, den gesicherten Ausgangszustand der berührten Dateien wiederherzustellen. Scheitert auch die Rücknahme, bleibt der Fehler für die Diagnose sichtbar.

## Was der Worker übergibt und wer entscheidet

An dieser Stelle endet der Auftrag des Modells, einen Änderungsvorschlag zu formulieren. Jetzt zählt, welche Änderungen der Worker im Arbeitsbereich tatsächlich anwenden konnte. Erst an dieser Fassung lässt sich prüfen, welche Dateien betroffen sind und ob der Code die vereinbarten Tests besteht.

Nach erfolgreicher Bearbeitung schreibt der Worker die Änderung als Commit auf den Arbeitsbranch. Für die Prüfung bindet der **Governance-Core** Repository, Ausgangs- und Zielcommit, Akzeptanzvertrag und geltende Prüfregeln aneinander. Er bewertet den vollständigen Git-Unterschied. Überschreitet dieser das zulässige Limit, bleibt die Änderung unbewertet.

Für die Bestenliste ergeben sich daraus zwei getrennte Fragen. **Blieb die Änderung im erlaubten Umfang?** Das lässt sich an den tatsächlich geänderten Pfaden prüfen. **Sortiert die Anwendung auch bei Punktgleichheit richtig?** Ein Verhaltenstest kann dafür zwei punktgleiche Einträge mit unterschiedlich geschriebenen Namen vorgeben und ihre Reihenfolge im Ergebnis prüfen. Der Test muss am vorgelegten Kandidaten bestehen. Im Dashboard zeigt *Workflow* die erreichten Schritte, Kriterien, Testergebnisse und SCM-Verweise. *LLM & Kosten* zeigt die beobachteten Modellaufrufe. Eine menschliche Abnahme, ein Produktreview und die Übernahme im SCM folgen den jeweils geltenden Regeln.

Auch ein extern erzeugter Commit kann zu einem menschlich freigegebenen Plan eingereicht werden. Dieser passive Weg nutzt passende vorhandene Nachweise. Fehlen sie, bleibt die Verifikation ausstehend. Die Einreichung startet keinen fremden Worker. [Externe Kandidaten und Prüfanschlüsse](external-evidence.md) · [Gates, Tests und Sicherheitsprüfungen](checks.md)

## Anwendung, Konfiguration und technische Referenz

- **Einen Auftrag ausführen und verfolgen.** Der Lauf setzt ein eingerichtetes Repository, eine nutzbare Modellroute und einen verfügbaren Git-Arbeitsbereich voraus. Die CLI-Referenz beschreibt den Einzelaufruf mit `samuel run`, das Dashboard die Ansichten für Fortschritt, Modellaufrufe und Blockaden. [CLI-Bedienung](../reference/quellen/readme-technical.md#16-cli-reference) · [Dashboardansichten](../operations/quellen/dashboard.md#alle-dashboardbereiche)
- **Planung und Modellwahl.** Die Planungsreferenz erklärt den Weg vom Issue zur freigegebenen Planfassung. Die Anbieterkonfiguration beschreibt die wirksame Modellroute für die Umsetzung. [Planung und Freigabe](../workflows/quellen/pipeline-planning.md) · [Anbieter und Modellroute](../operations/quellen/agent-configuration-reference.md#configquelle-und-tatsächlich-gewählte-route)
- **Die Auswahl oder einen Patch nachvollziehen.** Die technische Worker-Referenz beschreibt Dateifilter, Architekturregeln, Kontextaufbau, Patchformate und Fehlergründe. Die zugehörige Konfigurationsübersicht nennt die Einstellungen für Dateiauswahl und Architektur. Die Gate-Referenz beginnt beim erzeugten Commit. [Kontexteinstellungen](../workflows/quellen/pipeline-issue-to-llm.md#anhang-config-dateien) · [Kontextaufbau und Patchverarbeitung](../workflows/quellen/pipeline-issue-to-llm.md) · [Prüfung des Kandidaten](../workflows/quellen/pipeline-pr-gates.md)

[Technisch vertiefen · Sprachanalyse im Worker ergänzen](../development/extensions.md#eine-sprache-für-den-codekontext-ergänzen)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#referenz-worker-ast-skeleton-und-codekontext) |
