# Funktionsübersicht

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Funktionsübersicht**
<!-- /Pfadanzeige -->

[Vom leeren Dockerhost bis zum geprüften Merge](../getting-started/pilot.md) · [Fehlerbericht und DEBUG](../operations/debug.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Ein Beispielauftrag zeigt, wie die Funktionen von S.A.M.U.E.L. bei einer Softwareänderung zusammenspielen. Die Funktionsnamen führen zu den einzelnen Erklärungen. Die technische [Pipeline-Übersicht](../workflows/quellen/readme.md#pipeline-übersicht) zeigt dazu die Übergänge zwischen Planung, Umsetzung, PR-Prüfungen und Auswertung.

> **Beispielauftrag · Eine Zahlung, zwei Bestätigungen**
>
> Ein Kunde bezahlt seine Rechnung in einer App. Die Bestätigung auf dem Bildschirm lässt auf sich warten, also klickt er noch einmal. Als das Entwicklungsteam den Fall untersucht, findet es beim Zahlungsdienst eine einzige Zahlung. In der Buchungsanwendung stehen dafür zwei Buchungen: Der Zahlungsdienst hat dieselbe Bestätigung nach einer Zeitüberschreitung erneut zugestellt.
>
> Wie behebt das Team diesen Fehler, ohne eine echte zweite Zahlung zu übersehen? Die abgesetzten Absätze begleiten diesen fiktiven Auftrag im Standardablauf vom ersten Issue bis zum Merge. Die Tabellen zeigen auch Möglichkeiten für andere Fälle, etwa die automatische Auftragsauswahl oder einen Wiederanlauf nach einer Unterbrechung.

## Was sich für den Betrieb seit a59 ändert

**Neu in a61.** Die Planung vergleicht verlangte Dateiänderungen mit dem erlaubten Umfang und zeigt an, welche positiven Suchtexte bereits im ausgewählten Bestand vorkommen. Eine Checkbox im Auftrag bindet auch die Korrektur des Entwurfs. Pfade in Codeblöcken und markierten Zitatzeilen begründen keine Änderung. Ein Treffer belegt noch keine funktionierende Schaltfläche. Prüfe deshalb, welche Wirkung tatsächlich fehlt. [Den Plan prüfen](../workflows/plan-approval.md) · [Bei einer Sperre vorgehen](../workflows/stopp.md)

**Seit a60**

| Bereich | Was du jetzt prüfen kannst |
| --- | --- |
| [Zugang und Betriebsstart](../getting-started/install.md) | Lokaler Zugang, ausdrücklich bestätigtes HTTP oder HTTPS-Proxy. Der Host kann den Start im Hintergrund fortsetzen. Die Bereitschaft im Dashboard nachlesen. |
| [Ersteinrichtung](../getting-started/setup.md) | Ein Admin-Konto reicht. Anbieter einzeln speichern. Nach einem zur Wiederholung freigegebenen Startfehler die wieder angezeigten Repositoryangaben kontrollieren. |
| [Manuelle Modellübergabe](llm-routing.md#die-dateibrücke-im-betrieb-prüfen) | Dateizugriff ohne Modell-ID prüfen. Den Dateiaustausch und den tatsächlichen Aufgabenerfolg getrennt kontrollieren. |
| [Modellkosten und Reserven](llm-routing.md#warum-zählt-meine-reserve-nicht-zum-angezeigten-limit) | Angewendete von lediglich gespeicherter Reserve unterscheiden. |
| [Plan und Fundstellen](planning.md) | Verknüpfte lokale Stylesheets und ermittelte Stellen im Plan lesen. Verzeichnisse und Prüfhinweise erweitern die Erlaubnis zur Bearbeitung nicht automatisch. |
| [Review und Einzelstart](../workflows/stopp.md#review) | Geänderte Tests am geforderten Gegenstand gegenprüfen. Ein PR kann trotz CLI-Fehlermeldung existieren. |
| [Lokaler Fehlerbericht](../operations/debug.md) | Technischen Auszug und bei wirksamem DEBUG Funktionsspur lesen. [Kennungen nachschlagen](../reference/diagnosecodes.md). |

## Auftrag erfassen und starten

Das Team beschreibt im **Issue** seines Gitea- oder GitHub-Projekts, was passiert ist und welches Verhalten es erwartet. Ein Teammitglied kann den Auftrag mit der Issue-Nummer starten. **Watch** kann geeignete Issues nach den Regeln des gewählten Profils automatisch zur Bearbeitung auswählen. [Einzelauftrag starten oder Watch verwenden](../workflows/run.md#einzelauftrag-und-watch)

> **Unser Beispiel.** Das Issue heißt „Doppelte Buchung bei erneut zugestellter Zahlungsbestätigung“. Das Team hält zwei Erwartungen fest: Kommt dieselbe Bestätigung noch einmal an, bleibt es bei einer Buchung. Bezahlt der Kunde tatsächlich zweimal, müssen beide Zahlungen im Buchungssystem erscheinen.
>
> Ein Teammitglied startet den Auftrag im Standardprofil. Im Dashboard unter *Workflow* kann es den Lauf verfolgen. Rückfragen stellt S.A.M.U.E.L. direkt im Issue. Dort veröffentlicht es später auch den Plan zur Freigabe.

| Feature | Funktion |
|---|---|
| [**Workflowprofile**](profiles.md#übergänge-der-workflowprofile) | Unterschiedliche Profile steuern Planung, Automatisierung, Freigaben und weitere Schritte. |
| [**Watch und automatische Auftragsauswahl**](profiles.md#auswahl-und-automatisierung) | Watch sucht nach Issues mit dem Startlabel `ready-for-agent`. Es kann die Planung anstoßen, wenn das Issue die Risikogrenze des Profils einhält und für einen Lauf zugelassen ist. |

## Planung und KI-gestützte Entwicklung

Der Referenz-Worker liest das Issue und ermittelt den zugehörigen Git-Stand. Für die Planung durchsucht er den Quellcode lokal, ohne ein Sprachmodell aufzurufen. Bei Python liest ein Parser aus dem **abstrakten Syntaxbaum (AST)** Namen und Zeilenbereiche von Klassen und Funktionen. Daraus baut der Worker ein Strukturverzeichnis, das **Skeleton**. Passende Einträge helfen dem Planer, vorhandene Dateien und Funktionen im Plan zu benennen.

Der **Planer** ist das für diese Aufgabe konfigurierte Sprachmodell (LLM). Der Betreiber wählt eine Modell-ID bei einem unterstützten Anbieter oder lokalen Dienst und kann die Arbeitsanweisung, den **Prompt**, für jede Aufgabe anpassen. Dasselbe Modell kann mehrere Rollen übernehmen. Als Planer entwirft es aus dem Issue und dem verfügbaren Projektkontext die Arbeitsschritte und schlägt vor, welche Dateien oder Bereiche geändert werden dürfen. Eine **Checkliste mit Akzeptanzkriterien** hält fest, was die spätere Änderung nachweislich leisten muss.

> **Woran erkennt die Anwendung dieselbe Zahlung?** Dazu kann der Planer im Issue nachfragen. Im Beispiel erklärt das Team, dass bei einer erneuten Zustellung die Zahlungskennung gleich bleibt. Eine zweite Zahlung hat eine eigene Kennung. Der erste vereinbarte Test spielt dieselbe Bestätigung zweimal ein, der zweite meldet zwei Zahlungen mit unterschiedlichen Kennungen. Das Team möchte außerdem die sichtbaren Buchungen fachlich abnehmen und nimmt dies als manuelles Kriterium in den Plan auf.

Vor der Veröffentlichung prüft S.A.M.U.E.L. den Entwurf mit festen Regeln: Greift er die im Issue genannten Anforderungen auf? Passen seine Datei- und Symbolangaben zum Projektstand? Lassen sich die Akzeptanzkriterien prüfen? Diese Vorprüfung läuft ohne LLM. Für eine nötige Korrektur des Entwurfs kann der Worker das Planungsmodell höchstens einmal erneut aufrufen. Ein umfangreicher Plan kann eine **Komplexitätswarnung** auslösen. Empfiehlt die Vorprüfung auch nach dem zulässigen Korrekturversuch eine Aufteilung, hält die Planung an.

> **Welche Fassung soll der Worker umsetzen?** Im Beispiel liest eine berechtigte Person den geprüften Plan im Issue. Er umfasst die Verarbeitung der Zahlungsbestätigung und die zugehörigen Tests. Die Checkliste nennt die beiden Tests und die fachliche Abnahme. Die Person gibt diese Planfassung frei.

<details>
<summary>Produktaufnahme ansehen · Ein Plan im Gitea-Issue</summary>

![Gitea-Plankommentar mit vorgesehenen Dateien und sechs Akzeptanzkriterien](../../../docs/images/product-captures/gitea-plan-contract.png)

*Diese Aufnahme stammt aus einem anderen dokumentierten Auftrag. Der Plan wartet auf die menschliche Freigabe.* [Planung vom Issue bis zur Freigabe](../workflows/quellen/pipeline-planning.md)

</details>

| Feature | Funktion |
|---|---|
| [**Issue-basierte Planung**](planning.md#einen-auftrag-planen) | Der Plan nennt die erlaubten Änderungen und die Kriterien, anhand derer das Team das Ergebnis prüfen kann. |
| [**Rückfragen und Klärung**](planning.md#rückfragen-an-die-planfassung-binden) | Bei unklaren Anforderungen fragt der Planer nach. Die Antwort gehört zu der Planfassung, die anschließend geprüft wird. |
| [**Menschliche Freigaben**](planning.md#kriterien-und-abnahme) | Eine berechtigte Person gibt den Plan frei. Ist später eine fachliche Abnahme vorgesehen, bestätigt sie das vereinbarte Ergebnis für den geprüften Code-Stand. |
| [**Planprüfung und Begrenzung des Modellkontexts**](reference-worker.md#vom-auftrag-zu-den-passenden-dateien) | Prüft Dateianker und Kriterien vor der Umsetzung. Bei großen Dateien kann das Modell einzelne Zeilenbereiche nachfordern. |

## Den Code für die Umsetzung finden

Nach der Freigabe prüft der Worker, ob Issue, Plan und Ausgangscommit noch zusammenpassen. In einer eigenen Git-Arbeitskopie stellt er für die Umsetzung den Code aus diesem Stand neu zusammen. Auch die Symbol- und Textsuche, die Auswahl der Zeilen und der Aufbau des Inhaltsverzeichnisses laufen lokal ohne Modellaufruf. Er berücksichtigt die im Plan genannten Dateien, sucht nach passenden Funktionsnamen und Textstellen und bezieht vorhandene Architekturregeln des Projekts ein. Ein Skeleton hilft beim Finden der Stellen. Ob die Auswahl fachlich ausreicht und die Änderung funktioniert, zeigt sich erst bei der Bearbeitung und Prüfung.

> **Was bekommt der Coder zu lesen?** Im Beispiel verarbeitet eine Python-Funktion die Zahlungsbestätigung. Angenommen, die Datei enthält außerdem die Abrechnung und den Versand von Belegen. Für den Auftrag ist vor allem die Funktion wichtig, die eine Buchung anlegt. Der Worker kann dem für die Umsetzung eingerichteten LLM (**Coder**) den Quelltext dieser Funktion mit einigen angrenzenden Zeilen schicken. Eine kurze zugehörige Testdatei kann er vollständig beilegen. Der Coder erhält diese Stellen zusammen mit dem freigegebenen Plan und seinem Umsetzungsprompt.
>
> Fehlt etwa der Teil, an dem die Zahlungskennung aus der Nachricht gelesen wird, kann der Coder mit `SLICE` die entsprechenden Zeilen nachfordern. Findet der Worker in einer großen Datei zunächst keine passende Stelle, kann er vorhandene Funktionsnamen und Zeilenbereiche als Inhaltsverzeichnis (**TOC**) übermitteln. So kann das Modell angeben, welchen Abschnitt es braucht.

**Welche Struktur erkennt der Worker?** Das hängt von der Sprache und dem verfügbaren Parser ab. Für Python liefert der Parser auch Hinweise auf Aufrufe innerhalb einer Datei. Eine vollständige Architekturkarte aller Abhängigkeiten entsteht daraus nicht.

| Sprache oder Dateityp | Was bei der Auswahl helfen kann |
|---|---|
| Python | Aus dem abstrakten Syntaxbaum (AST) gewinnt der Worker Klassen, Funktionen und Zeilenbereiche. Lokale Aufrufbeziehungen zeigen etwa, welche Funktion innerhalb einer Datei die Buchungsfunktion aufruft. |
| JavaScript und TypeScript | Mit installiertem Tree-sitter-Parser und passender Grammatik stehen erkannte Deklarationen zur Verfügung. |
| Go und SQL | Textmuster erkennen unter anderem Go-Funktionen und SQL-Tabellen. |
| JSON, YAML und TOML | Schlüssel und Abschnitte helfen dabei, relevante Konfiguration zu finden. |

Entwickler können die Strukturerkennung erweitern. Dazu registrieren sie für die gewünschten Dateiendungen einen eigenen Skeleton-Builder. Er kann beispielsweise einen sprachspezifischen Syntaxbaum auswerten und Symbolnamen, Zeilenbereiche und erkannte Aufrufbeziehungen liefern. [Eine Sprache für den Codekontext ergänzen](../development/extensions.md#eine-sprache-für-den-codekontext-ergänzen)

| Feature | Funktion |
|---|---|
| [**Referenz-Worker**](reference-worker.md#aufgaben-des-referenz-workers) | Der mitgelieferte Worker bearbeitet den Code mithilfe eines Sprachmodells. Der Governance-Core prüft, ob die Änderung weitergegeben werden darf. |
| [**AST, Skeleton und Codekontext**](reference-worker.md#was-das-skeleton-über-den-code-verrät) | Der Worker nutzt unter anderem die Struktur von Klassen und Funktionen, um dem Sprachmodell die für den Auftrag relevanten Codeausschnitte zu geben. |

## Sprachmodelle und Ressourcensteuerung

Für Planung, Umsetzung und Review können Betreiber unterschiedliche Modelle und Arbeitsanweisungen festlegen. Ein eigenes Tokenbudget begrenzt den Verbrauch über den gesamten Auftrag.

**Was prüft der Context-Validator vor dem ersten Coder-Aufruf?** Der Worker setzt aus Auftrag, freigegebenem Plan, Arbeitsanweisung und ausgewähltem Quelltext die Anfrage zusammen. Der Validator prüft sie lokal. Fehlt jeder Hinweis auf Code oder ist die Anfrage nach seiner Größenschätzung zu klein oder zu groß, stoppt der Lauf vor dem Modellaufruf. Gibt es etwa Texttreffer, aber keine konkret geladene Datei, kann der Validator eine Warnung ausgeben. Ob die gewählte Buchungsfunktion den Fehler tatsächlich verursacht, ergibt sich erst aus der fachlichen Untersuchung. [Context-Validator und Prüffälle](../workflows/quellen/pipeline-issue-to-llm.md#k13--validate_context)

> **Was unterscheidet die Aufträge an Planer, Coder und Reviewer?** Der Planer sollte festlegen, wie sich die beiden Zahlungsfälle prüfen lassen. Der Coder soll jetzt die Buchungsfunktion und die vereinbarten Tests ändern. Später bekommt das Review-Modell den tatsächlichen Codeunterschied zur Beurteilung. Für jede dieser Aufgaben gelten die eingerichtete Modellroute und der zugehörige Prompt.

| Feature | Funktion |
|---|---|
| [**Freie Modellwahl**](llm-routing.md#modellkennung-frei-wählen) | Modell-IDs können unabhängig von einem festen Vorschlagskatalog eingegeben werden. |
| [**Cloud- und lokale Modelle**](llm-routing.md#cloudanbieter-und-lokale-endpunkte) | Unterstützte Anbieter umfassen unter anderem OpenAI, Anthropic, DeepSeek, Gemini, OpenRouter, Ollama und LM Studio. |
| [**Aufgabenbezogenes LLM-Routing**](llm-routing.md#für-jede-aufgabe-ein-passendes-modell) | Planung, Umsetzung, Review und Healing können unterschiedliche Anbieter und Modelle nutzen. |
| [**Fallback-Routing**](llm-routing.md#ersatzrouten-und-vorübergehende-störungen) | Ist der gewählte Modellanbieter vorübergehend nicht erreichbar, kann S.A.M.U.E.L. einen eingerichteten Ersatzanbieter nutzen. |
| [**Zeitabhängige Modellrouten**](llm-routing.md#welche-route-beim-aufruf-gilt) | Modellzuordnungen lassen sich für definierte Zeitfenster konfigurieren. |
| [**Individuelle Prompts**](llm-routing.md#prompts-anpassen-und-aktivieren) | Arbeitsanweisungen können für einzelne Aufgaben und passende Anbieter- oder Modellkontexte angepasst werden. |
| [**Tokenbudgets**](llm-routing.md#verbrauch-kosten-und-qualität-beurteilen) | Betreiber können die Länge einzelner Modellantworten und den gesamten Tokenverbrauch eines Auftrags begrenzen. |
| [**Kosten- und Qualitätsinformationen**](llm-routing.md#beobachtete-qualität-und-externe-vergleichsdaten) | Beobachteter Verbrauch, Kostenschätzungen und optionale Benchmarkdaten unterstützen die Modellauswahl, ohne sie automatisch vorzuschreiben. |
| [**Manuelle Modellübergabe**](llm-routing.md#modellanfragen-über-dateien-austauschen) | Tauscht Modellanfrage und Antwort über Dateien aus, wenn kein direkter Anbieteraufruf genutzt wird. |
| [**Wiederholung und Anbietersperre**](llm-routing.md#ersatzrouten-und-vorübergehende-störungen) | Wiederholt vorübergehend fehlgeschlagene Aufrufe nach Konfiguration und nimmt wiederholt gestörte Anbieter zeitweise aus der Route. |

## Änderung anwenden und zur Prüfung übergeben

Der Coder liefert seinen Änderungsvorschlag als Patch. Der Worker prüft die Zielpfade und wendet die Änderungen selbst in seiner Arbeitskopie an. Passt ein vorgeschlagener Ersatz nicht zum vorhandenen Quelltext, kann der Worker dem Coder die betroffene Stelle für eine begrenzte Korrekturrunde zurückgeben. Bei einer Python-Datei prüft er auch die Syntax des vorgeschlagenen Inhalts. Ob sich die Buchungsanwendung richtig verhält, untersuchen anschließend die vereinbarten Tests. [Modellrunden und Patchverarbeitung](../workflows/quellen/pipeline-issue-to-llm.md#k14--run_llm_loop)

> **Was soll sich im Buchungssystem ändern?** Liegt für die Zahlungskennung schon eine Buchung vor, soll die erneute Bestätigung keine weitere auslösen. Bei einer neuen Kennung soll die Anwendung wie bisher buchen. Der Worker übernimmt die vorgeschlagenen Änderungen an der Buchungslogik und den Tests, speichert sie als Commit und überträgt ihn auf den Arbeitsbranch. Damit hat das Team einen konkreten Stand, an dem sich beide Fälle prüfen lassen.

| Feature | Funktion |
|---|---|
| [**Strukturierte Codeänderungen**](reference-worker.md#wie-aus-codekontext-eine-änderung-wird) | Patches anwenden, Zielpfade kontrollieren und fehlgeschlagene Bearbeitungsschritte im verwalteten Arbeitsbereich zurücknehmen. |

## Qualität, Sicherheit und Governance

### Die 13 internen PR-Gates vor dem Pull Request

Vom Issue bis zum Merge gibt es mehrere Prüfentscheidungen. Die Planprüfung und die menschliche Planfreigabe sind bereits erfolgt. Jetzt liegt erstmals die Codeänderung vor, die S.A.M.U.E.L. mit dem freigegebenen Plan vergleichen kann. **Hier greifen im Standardablauf die 13 internen PR-Gates.** Das Profil bestimmt, welche Befunde warnen und welche den Pull Request blockieren.

Die Gates arbeiten nach hinterlegten Regeln ohne eigenen LLM-Aufruf. Blockiert schon eine vorgeschriebene Vorprüfung, wird der Code des Kandidaten für die Akzeptanztests gar nicht gestartet. Bei der Buchungskorrektur vergleicht etwa Gate 7b die tatsächlich geänderten Dateien mit dem erlaubten Umfang. Gate 11 prüft die Nachweise für die vereinbarten Kriterien an diesem Commit. Gate 12 fasst zusammen, ob diese Nachweise vollständig sind. Das spätere Produktreview, die Projekt-CI und der Branchschutz haben jeweils eigene Aufgaben. [Alle 13 PR-Gates und ihre Wirkung](checks.md#was-die-13-internen-gates-entscheiden)

> **Löst die Änderung beide Zahlungsfälle?** Nach den erforderlichen Vorprüfungen laufen die vereinbarten Tests in einer separaten Arbeitskopie dieses Commits. Im Beispiel führt der für das Python-Projekt eingerichtete Test-Runner beide Fälle aus. Das Team prüft die Ergebnisse: Wie viele Buchungen sind nach der erneut zugestellten Bestätigung sichtbar? Wie viele nach zwei verschiedenen Zahlungen?
>
> Würde die zweite Zahlung unterdrückt, müsste der zugehörige Test fehlschlagen und der Pull Request bliebe blockiert. Im Beispiel bestehen beide Tests. Für die vereinbarte fachliche Abnahme kontrolliert eine berechtigte Person am selben Stand die Buchungen: eine nach doppelter Zustellung, zwei bei zwei Zahlungen. Im Issue bestätigt sie das offene Kriterium mit dem dort für diesen Stand angegebenen Abnahmebefehl.

**Wenn ein Test scheitert.** Bei einem dafür vorgesehenen, eindeutig fehlgeschlagenen Kriterium kann ein einmaliger [Healing-Versuch](recovery.md#healing) folgen. Das Modell erhält den Fehlerbefund als Grundlage für die Korrektur. Entsteht ein neuer Commit, durchläuft er die Prüfungen erneut. Eine ausstehende menschliche Abnahme bleibt bei der zuständigen Person.

<details>
<summary>Produktaufnahme ansehen · Gate-Ergebnisse in Gitea</summary>

![Gitea-Tabelle mit den Ergebnissen einzelner Gates und einem Hinweis zur fehlenden Testabdeckung](../../../docs/images/product-captures/gitea-gate-results.png)

*Die Aufnahme zeigt einen anderen dokumentierten Änderungskandidaten. Beim Lesen zählt auch der Befundtext: Für die Testabdeckung lag hier kein Coverage-Bericht vor.* [Vom Code zum Pull Request](../workflows/quellen/pipeline-pr-gates.md)

</details>

| Feature | Funktion |
|---|---|
| [**13 interne PR-Gates**](checks.md#was-die-13-internen-gates-entscheiden) | Kontrollieren unter anderem Branch, Planbezug, Dateiumfang, Architekturregeln, Syntax, Akzeptanznachweise und Änderungsrisiken. |
| [**Vier zusätzliche Prüfadapter**](checks.md#prüfadapter-und-wirkung) | Ergänzen Geheimnis- und Pfadschutz sowie Hinweise zur Python-Importauflösung und dateibezogenen Testabdeckung. |
| [**Sieben Akzeptanzkriterienarten**](planning.md#sieben-arten-von-akzeptanzkriterien) | Prüfen Dateien, Textvorkommen, Python-Importe, gezielte Tests und erforderliche menschliche Abnahmen. |
| [**Scopekontrolle**](checks.md#den-tatsächlichen-änderungsumfang-prüfen) | Vergleicht die tatsächlich geänderten Dateien mit dem freigegebenen Plan. So fällt auf, wenn der Worker auch eine Datei außerhalb seines Auftrags geändert hat. |
| [**Security-Funktionen**](checks.md#sicherheitsbefunde-und-übersprungene-tests) | Beinhaltet vorhandene Secret-Prüfungen, Sicherheitsereignisse und technische Zuordnungen zu OWASP-Risikokategorien. |
| [**Externe Prüfanschlüsse**](external-evidence.md#externe-prüfungen) | Der Gitea-Leser bewertet vorhandene Laufdaten. Der gesonderte Anschluss für externe Prüfaufträge ist deaktiviert und betrieblich noch nicht qualifiziert. |
| [**Schutz vor riskanten Aufträgen und Git-Aktionen**](checks.md#riskante-aufträge-und-git-aktionen) | Markiert verdächtige Anweisungen im Auftrag. Für eigene Git-Aufrufe gelten gesonderte Schranken gegen destruktive Aktionen. |
| [**SARIF-Export**](audit.md#ausgewählte-befunde-als-sarif-exportieren) | Ermöglicht die Ausgabe ausgewählter Sicherheitsbefunde in einem standardisierten Format. |
| [**Compliance-Zuordnungen**](audit.md#nachweise-frameworks-zuordnen) | Ordnen vorhandene technische Nachweise bestimmten Frameworks zu, ohne daraus automatisch Konformität abzuleiten. |
| [**Externe Kandidatenprüfung**](external-evidence.md#einen-externen-kandidaten-bewerten) | Prüft einen fremd erstellten Git-Stand gegen den menschlich freigegebenen Plan und bereits vorliegende passende Nachweise. |
| [**Lokale Testausführung**](external-evidence.md#tests-in-einer-separaten-arbeitskopie) | Führt den vereinbarten Test mit einem passenden, verfügbaren Runner in einer separaten Arbeitskopie aus. |
| [**Datenschutz und Aufbewahrung**](audit.md#sicherheit-und-datenschutz) | Filtert konfigurierte personenbezogene Muster vor Modellanfragen und zeigt, welche Daten eine Aufbewahrungsregel erfasst. |

## Review, Audit und Nachvollziehbarkeit

Nach bestandenen Pflichtprüfungen erstellt S.A.M.U.E.L. einen Pull Request. Im Standardablauf beurteilt das Produktreview den konkreten Codeunterschied. Die Projekt-CI prüft den Stand nach ihren eigenen Regeln. Gitea oder GitHub setzt beim Merge die Berechtigungen und Schutzregeln des Zielbranches durch.

> **Kann das Team die Buchungskorrektur übernehmen?** Im Pull Request sieht das Team den geprüften Commit und die Gate-Ergebnisse. Käme im Review noch eine Änderung hinzu, bräuchte der neue Stand passende Nachweise und ein eigenes Review. Im Beispiel bleibt der Commit unverändert. Sobald das Review und die vorgeschriebenen CI-Prüfungen erfolgreich abgeschlossen sind und der Branchschutz die Übernahme erlaubt, führt eine berechtigte Person den Merge durch.

**Wo sieht das Team die geänderten Codezeilen?** Im Gitea-Pull-Request führt *Geänderte Dateien* zum vollständigen Vergleich der vorgeschlagenen Änderung. Dort lässt sich für jede Datei lesen, welche Zeilen entfernt (`−`) und welche hinzugefügt (`+`) wurden. Für den Zahlungsauftrag wären das die Buchungslogik und die beiden zugehörigen Tests. Unter *Commits* stehen die einzelnen Commits des Arbeitsbranches.

<details>
<summary>Gitea ansehen · Geänderte Codezeilen und bestätigter Merge</summary>

![PR-Beschreibung mit drei geänderten Dateien und Ausschnitt aus der Sortierfunktion und ihren Tests](../../../docs/images/product-captures/gitea-pr-request-and-diff.png)

*Ein realer Bestenlistenauftrag: In der Sortierfunktion ändert sich die Reihenfolge der Punktzahlen. Darunter ist der neue Test zu sehen, der den höchsten Wert an erster Stelle erwartet. Die Aufnahme zeigt einen redigierten Ausschnitt aus der PR-Beschreibung.*

![Gitea-Kopf von PR 15 mit Status Zusammengeführt, Zielbranch main und Reiter Geänderte Dateien](../../../docs/images/product-captures/gitea-human-merge-header.png)

*Der Kopf von PR #15 zeigt die Übernahme nach `main`, den maskierten Mergeakteur, einen Commit und drei geänderte Dateien (+12/−2 Zeilen). Die Kennung des Mergecommits ist im Bildausschnitt nicht sichtbar.* [Herkunft der Gitea-Aufnahmen](../workflows/quellen/readme.md#auftrag-plan-und-candidate)

</details>

| Feature | Funktion |
|---|---|
| [**Strukturiertes Produktreview**](review-merge.md#den-änderungskandidaten-reviewen) | Das Review beurteilt den Unterschied zwischen dem ursprünglichen und dem vorgeschlagenen Code. Sein Urteil gilt für den geprüften Stand. |
| [**Gitea- und GitHub-Anbindung**](external-evidence.md#issues-und-pull-requests-in-gitea-und-github) | Bindet Issues, Branches, Pull Requests und unterstützte SCM-Ereignisse ein. |
| [**CI- und Branchschutzprüfung**](review-merge.md#projekt-ci-und-branchschutz) | Vor der Übernahme zählt, ob die vorgeschriebenen Projektprüfungen für den aktuellen Stand erfolgreich waren. Gitea oder GitHub setzt die Schutzregeln des Zielbranches durch. |
| [**Auto-Merge**](review-merge.md#bedingungen-der-übernahme) | Kann unter ausdrücklich erfüllten Voraussetzungen eine zulässige Übernahme automatisieren; standardmäßig deaktiviert. |

### Vom Merge zurück zum Auftrag

**Was lässt sich aus den Prüfergebnissen ablesen?** Parallel zur Entscheidung über den Pull Request wertet S.A.M.U.E.L. die verfügbaren Gate-Nachweise nach festen Regeln aus. Dafür braucht es kein LLM. Ein berechenbarer Score fasst die gebundenen Ergebnisse zusammen. Über PR, Review oder Merge entscheidet dieser Wert nicht. [So entsteht die Qualitätsbeobachtung](../workflows/quellen/pipeline-evaluation.md#verantwortungsgrenze)

> Nach dem Merge zeigt das Git-System den tatsächlich übernommenen Commit. Über den Pull Request und seine Vorgangskennung kann das Team später die Gate-Ergebnisse in der Auditspur und die Planfreigabe im zugehörigen Issue wiederfinden.

Für eine spätere Prüfung sind zwei Git-Stände wichtig. Der letzte Commit des Arbeitsbranches bezeichnet die Fassung, auf die sich Gates, Review und Pflicht-CI beziehen. Der nach der Übernahme im Zielbranch verzeichnete Commit belegt das Ergebnis des Merges. Beide Kennungen können unterschiedlich sein. Modellverbrauch und Kostenschätzung lassen sich beim zugehörigen Lauf im Dashboard nachlesen.

Wie diese Zuordnung bei einem tatsächlich ausgeführten Auftrag aussieht, zeigt das [Prüfprotokoll zum Ranglistenlauf](../assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf).

| Feature | Funktion |
|---|---|
| [**Commitgebundene Nachweise**](audit.md#eine-entscheidung-später-untersuchen) | Verknüpfen Prüfergebnisse mit dem passenden Code-Stand und den jeweiligen Regeln. |
| [**Audit-Trail**](audit.md#ereignisse-entlang-eines-auftrags-lesen) | Dokumentiert erfasste Ereignisse, Entscheidungen und ihre Herkunft. |
| [**Integritätsprüfung**](audit.md#integrität-der-auditspur-prüfen) | Ermöglicht die Überprüfung entsprechend gesicherter Auditprotokolle auf Veränderungen. |
| [**Modellherkunft und Commit-Signatur**](audit.md#modellherkunft-und-commit-signatur) | Git-Vermerke können die Modellbeteiligung ausweisen. Eine gesondert konfigurierte Signatur macht die Herkunft eines Commits prüfbar. |
| [**SCM-Ereignisse und Berechtigungsdiagnose**](dashboard.md#scm-ereignisse-und-berechtigungen-einordnen) | Ordnet Webhook-Zustellungen ein und zeigt, welche konkreten SCM-Operationen mit den eingerichteten Rechten gelingen. |

## Dashboard, Betrieb und Erweiterungen

Das Dashboard begleitet den gesamten Auftrag. Unter *Workflow* sieht das Team, welchen Schritt ein Lauf erreicht hat oder warum er wartet. Bricht der Lauf etwa zwischen Commit und Übertragung auf den Arbeitsbranch ab, kann [Resume](recovery.md#resume) den gespeicherten Stand mit Git und SCM abgleichen und einen unterstützten Abschlussschritt fortsetzen. Dafür muss der Coder seine Antwort nicht noch einmal erzeugen. Für die Anbindung eigener Werkzeuge stehen CLI, HTTP-API und die dokumentierten Erweiterungspunkte zur Verfügung.

> **Beim Rückblick auf die Buchungskorrektur** öffnet das Team den Lauf zur Issue-Nummer. Unter *Workflow* findet es die Freigabe, die Ergebnisse der Prüfungen und den Verweis zum Pull Request. Unter *LLM & Kosten* kann es nachvollziehen, welches Modell für einen Aufruf erfasst wurde und wie viele Eingabe- und Ausgabetokens dafür ausgewiesen sind.

<details>
<summary>Dashboard ansehen · Abschluss eines tatsächlich übernommenen Auftrags</summary>

![Workflowkarte mit Status merged, Branch, Qualitätsbeobachtung, Modellaufrufen, Tokens und Kosten](../../../docs/images/product-captures/workflow-merged-summary-2026-10-19.png)

*Dieser separate Lauf vom 19. Oktober 2026 zeigt den Branch `samuel/issue-1`, drei Modellaufrufe, 23.591 Tokens und geschätzte Kosten von 0,0033 EUR. Die Karte kennzeichnet die Qualitätsbeobachtung ausdrücklich als „nicht bindend“.* [Abschlussansicht und zugehöriger Mergecommit](../operations/quellen/dashboard.md#reale-abschlussansicht-des-positiven-freigabefalls)

</details>

### Was zeigt die Compliance-Ansicht?

Für die Buchungskorrektur lässt sich im Issue nachlesen, wer den Plan freigegeben hat. Im Audit lässt sich die Entscheidung dem Auftrag zuordnen. Die Ansicht *Compliance* hilft Prüfern, solche technischen Nachweise unter einer bestimmten Fragestellung zu lesen.

| Fragestellung | Wo die Prüfung ansetzt |
|---|---|
| **OWASP** · Welches Risiko betrifft ein Ereignis? | Vom zugeordneten Risikothema zum ursprünglichen Sicherheitsereignis und seinem Ergebnis gehen. Auch eine erfolgreich ausgeführte Kontrolle kann einer OWASP-Kategorie zugeordnet sein. Ausgewählte markierte Befunde lassen sich als [SARIF bereitstellen](../assurance/security.md#eine-sarif-datei-für-die-auswertung-bereitstellen). |
| **EU AI Act** · Wo waren Modell und Mensch beteiligt? | Den protokollierten Modellaufruf und die menschliche Freigabe getrennt nachlesen. Die in der Ansicht eingestellte Risikoklasse gibt der Betreiber an. |
| **DSGVO (GDPR)** · Welche Daten gehen an das Modell, welche bleiben im Audit? | Die tatsächlichen Empfänger, eingerichteten Datenfilter und Aufbewahrungsregeln des Projekts mit den dokumentierten Verarbeitungstätigkeiten abgleichen. |
| **Cyber Resilience Act (CRA)** · Welche Sicherheitsprüfungen sind belegt? | Von einer zugeordneten Kontrolle zum konkreten Prüfbericht, seinem Geltungsbereich und dem betroffenen Code-Stand gehen. |

Die Zuordnungen dienen der fachlichen Bewertung. Sie erteilen weder eine Mergefreigabe noch eine Konformitätsbestätigung. [Nachweise den vier Frameworks zuordnen](audit.md#nachweise-frameworks-zuordnen)

<details>
<summary>Dashboard ansehen · OWASP, EU AI Act, DSGVO und CRA</summary>

![Compliance-Ansicht mit den vier versionierten Framework-Zuordnungen](../../../docs/images/product-captures/compliance-framework-mappings-a29.png)

*Die Aufnahme zeigt die vier aufklappbaren Zuordnungen. Bei jeder steht die Version und der Hinweis „advisory“ für ihren beratenden Charakter.*

</details>

### Funktionen für Dashboard, Betrieb und Erweiterungen

| Feature | Funktion |
|---|---|
| [**Web-Dashboard**](dashboard.md#einen-auftrag-im-dashboard-verfolgen) | Zeigt Workflowfortschritt, Freigaben, Ergebnisse, Status und Blockiergründe. |
| [**LLM- und Promptverwaltung**](llm-routing.md#modellrouten-und-prompts-gemeinsam-aktivieren) | Konfiguriert Anbieter, Modelle, Aufgabenrouten und Arbeitsanweisungen. |
| [**LLM-Qualität und Kosten**](dashboard.md#modellbetrieb-und-qualität-vergleichen) | Stellt Verbrauch, Schätzwerte und vorhandene Qualitätsbeobachtungen dar. |
| [**Security- und Compliance-Ansichten**](dashboard.md#sicherheit-und-compliance-untersuchen) | Erschließen vorhandene Sicherheitsereignisse und deren technische Einordnung. |
| [**Rollen und Berechtigungen**](dashboard.md#rollen-sitzungen-und-automation) | Trennen Identitätsverwaltung, Betrieb, Audit und Beobachtung. |
| [**Health, Self-Check und Diagnose**](dashboard.md#gesundheitszustand-und-fehler-diagnostizieren) | Betreiber können prüfen, ob der Dienst erreichbar ist, und bei einer Störung untersuchen, welche Voraussetzung für den nächsten Schritt fehlt. |
| [**Healing**](recovery.md#healing) | Ein begrenzter automatischer Reparaturversuch für geeignete Kriterienfehler. |
| [**Replan**](recovery.md#replan) | Erstellt bei geänderten Anforderungen oder fehlerhafter Planung einen neuen Plan. |
| [**Resume**](recovery.md#resume) | Kann unterstützte unterbrochene Abschlussschritte kontrolliert fortsetzen. |
| [**Self-Mode**](self-mode.md#vom-auftrag-zum-änderungskandidaten) | Bearbeitet den eigenen Produktquellcode mit gesonderter Planfreigabe. Der Einsatz ist bis zur Stabilisierung zurückgestellt. |
| [**CLI und HTTP-API**](dashboard.md#cli-und-http-api) | Bieten Bedien-, Diagnose- und Integrationsmöglichkeiten. |
| [**Benachrichtigungen**](self-extensions.md#workflowereignisse-an-empfänger-melden) | Können Workflowereignisse über konfigurierte Anschlüsse wie Slack, Teams oder Webhooks weitergeben. |
| [**Erweiterungspunkte**](self-extensions.md#adapter-und-externe-consumer-erweitern) | Ermöglichen zusätzliche Adapter und begrenzte Integrationen innerhalb der jeweils vorhandenen Verträge. |
| [**Betriebs- und Dokumentationswerkzeuge**](self-extensions.md#changelog-und-dokumentationsprojektion) | Umfassen unter anderem Zustandsverwaltung, Changelog und die vorhandene Wiki-Projektion. |
| [**Projektbindung und Konfigurationswechsel**](dashboard.md#projektbindung-und-konfiguration-aktivieren) | Trennt gespeicherte Projekteinstellungen, aktive Bindung und Betriebsstart. Modellrouten und Prompts lassen sich im Leerlauf gemeinsam prüfen und aktivieren. |
| [**Recovery und Arbeitsbereiche**](recovery.md#wiederanlauf-und-sicherung) | Hilft, einen unterbrochenen Lauf mit Git und SCM abzugleichen, Arbeitsbereiche zu prüfen oder in Quarantäne zu nehmen und einen gesicherten Zustand kontrolliert wiederherzustellen. |
| [**Ereigniswiederholung und Fehlerwarteschlange**](self-extensions.md#fehlerhafte-zustellungen-gezielt-wiederholen) | Macht fehlgeschlagene Zustellungen sichtbar und erlaubt die gezielte erneute Zustellung an den betroffenen Empfänger. |
| [**Private Installation und Versionswechsel**](self-extensions.md#eine-private-installation-aktualisieren) | Bereitet eine bestimmte Version und erforderliche Sicherungen vor. Die Aktivierung am Host erfolgt gesondert durch den Betreiber. |

**Die Verfügbarkeit einzelner Funktionen hängt von Konfiguration, Workflowprofil, Zugriffsrechten und teilweise einer noch ausstehenden betrieblichen Qualifikation ab.** Der Funktionsumfang ist deshalb nicht gleichbedeutend mit einer pauschalen Zusage für jeden Betriebsfall.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#funktionsübersicht) |
