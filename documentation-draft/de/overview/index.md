# S.A.M.U.E.L. verstehen

<!-- Pfadanzeige -->
[Startseite](../index.md) → **S.A.M.U.E.L. verstehen**
<!-- /Pfadanzeige -->

[Vom leeren Dockerhost bis zum geprüften Merge](../getting-started/pilot.md) · [Mein Auftrag steht](../workflows/stopp.md)

**S.A.M.U.E.L. macht KI-gestützte Softwareentwicklung vom Auftrag bis zum Ergebnis nachvollziehbar, überprüfbar und auditierbar.**

In modernen Entwicklungsprozessen arbeiten Menschen, Sprachmodelle, Coding-Agenten, Git-Plattformen, Testsysteme, CI-Pipelines und Sicherheitswerkzeuge zusammen. Jedes dieser Systeme erfüllt eine eigene Aufgabe und liefert Ergebnisse. Die Informationen liegen jedoch häufig verteilt in Issues, Code-Repositories, Testberichten, Scanner-Ausgaben und Freigabeprozessen.

**S.A.M.U.E.L. verbindet diese Informationen zu einer zusammenhängenden Änderungskette.**

Damit wird nachvollziehbar:

- **Was beauftragt wurde:** Anforderungen, Plan, erlaubter Änderungsumfang und Akzeptanzkriterien.
- **Wer oder was beteiligt war:** Menschen, Sprachmodelle, Worker und unterstützte externe Werkzeuge.
- **Was tatsächlich entstanden ist:** geänderter Code, betroffene Dateien und der konkrete Git-Stand.
- **Was überprüft wurde:** Tests, Gates, Sicherheitsprüfungen und verfügbare externe Ergebnisse.
- **Welche Entscheidungen getroffen wurden:** Planfreigaben, fachliche Abnahmen, Reviews und Mergeentscheidungen.
- **Was das Ergebnis bedeutet:** Welche Nachweise vorliegen, welche Prüfungen fehlen und weshalb eine Änderung übernommen werden darf oder blockiert bleibt.

S.A.M.U.E.L. ersetzt diese Werkzeuge nicht. Es bildet eine **Governance- und Nachweisschicht** um den Entwicklungsprozess. Die Codebearbeitung übernimmt der mitgelieferte Referenz-Worker oder ein anderer Codeproduzent. Die Regeln und Nachweise werden mit dem jeweils betroffenen Auftrag und Code-Stand verknüpft.

**Der zentrale Grundsatz: Nicht der Produzent einer Änderung begründet ihr Vertrauen, sondern die überprüfbaren Ergebnisse und zulässigen Entscheidungen.**


---

Die Unterseiten unter **Verstehen** erklären die Stationen dieser Kette anhand konkreter Leserfragen. Über die [Funktionsübersicht](features.md) führt jeder Eintrag direkt zur passenden Erklärung. Für Änderungen am Produkt selbst ist der [Self-Mode](self-mode.md) implementiert. Sein Einsatz ist bis zur Stabilisierung zurückgestellt.

## 1. Was unterscheidet S.A.M.U.E.L. von bestehenden Werkzeugen?

Git verwaltet Quellcode. Coding-Agenten erstellen Änderungen. CI-Systeme führen automatisierte Prüfungen aus. Sicherheitsscanner suchen nach bestimmten Schwachstellen oder Risiken. Menschen beurteilen fachliche Anforderungen und treffen Entscheidungen.

Diese Werkzeuge beantworten jeweils unterschiedliche Fragen.

S.A.M.U.E.L. ergänzt eine übergreifende Perspektive: **Gehören die vorliegenden Informationen tatsächlich zu derselben Änderung, und welche Schlussfolgerung ist daraus zulässig?**

| Beteiligter | Aufgabe |
|---|---|
| **Governance-Core von S.A.M.U.E.L.** | Verbindet Auftrag, Plan, Änderungsstand, Regeln, Prüfergebnisse und Freigaben. Prüft, welche Übergänge zulässig sind. |
| **Referenz-Worker** | Plant und bearbeitet Code mit Unterstützung von Sprachmodellen. Arbeitet getrennt vom Governance-Core. |
| **Externe Coding-Agenten und Entwickler** | Können Änderungen unabhängig vom Referenz-Worker erstellen und geeignete Git-Kandidaten zur Prüfung bereitstellen. |
| **Gitea oder GitHub** | Verwalten Issues, Git-Commits, Branches, Pull Requests, Rechte und native Mergebedingungen. |
| **CI- und Testsysteme** | Führen die jeweiligen Projektprüfungen aus und liefern deren Ergebnisse. |
| **Interne Gates und Sicherheitsprüfer** | Kontrollieren definierte Eigenschaften einer Änderung, beispielsweise erlaubte Dateien, Syntax oder Geheimnismuster. |
| **Externe Scanner und Ausführungsumgebungen** | Liefern eigene Analyse- oder Ausführungsergebnisse. Welche Informationen S.A.M.U.E.L. verwenden kann, hängt vom jeweiligen Anschluss ab. |
| **Menschen** | Klären Anforderungen, genehmigen Pläne, beurteilen fachliche Kriterien und treffen die vorgesehenen Entscheidungen. |

Dabei unterscheidet S.A.M.U.E.L. drei Arten des Umgangs mit Ergebnissen:

**Beobachten:** Ein beteiligtes System meldet beispielsweise, dass ein CI-Lauf erfolgreich war.

**Zuordnen:** S.A.M.U.E.L. kann über einen unterstützten Anschluss prüfen, ob die verfügbaren Angaben zu Repository, Lauf und Code-Stand passen.

**Verbindlich anerkennen:** Ein Ergebnis darf nur dann eine bestimmte Entscheidung tragen, wenn die dafür geltenden Regeln und erforderlichen Nachweise erfüllt sind.

Ein grüner CI-Status, ein erfolgreicher Sicherheitsscan und eine menschliche Freigabe sind deshalb keine austauschbaren Aussagen.

*Wichtig:* S.A.M.U.E.L. erfasst nicht automatisch sämtliche internen Vorgänge jedes externen Werkzeugs. Die tatsächliche Nachweisreichweite richtet sich nach den vorhandenen Integrationen und deren Qualifikation.

[Produktbeschreibung][readme] · [Manifest][manifest] · [Verantwortung von Core, Worker und externen Systemen][grenze]

---

## 2. Die Änderungskette – vom Auftrag bis zum Ergebnis

Ein typischer Ablauf mit dem mitgelieferten Referenz-Worker kann folgendermaßen aussehen.

| Station | Was geschieht? | Was macht S.A.M.U.E.L. nachvollziehbar? |
|---|---|---|
| **1. Auftrag** | Ein Issue beschreibt die gewünschte Änderung. | Anforderung, Ausgangsstand und Zuordnung zum Zielrepository. |
| **2. Planung** | Ein Sprachmodell unterstützt die Planung. Offene Anforderungen können geklärt werden. | Planfassung, erlaubter Umfang und prüfbare Akzeptanzkriterien. |
| **3. Freigabe** | Ein berechtigter Mensch genehmigt den Plan, sofern das Profil dies verlangt. | Welche Planfassung durch welche zulässige Handlung freigegeben wurde. |
| **4. Codebearbeitung** | Der Referenz-Worker erstellt den Code im eigenen Git-Arbeitsbereich. | Tatsächlich geänderte Dateien und Bezug zur freigegebenen Aufgabe. |
| **5. Prüfungen** | Gates, Tests und unterstützte Prüfer untersuchen den Kandidaten. | Was geprüft wurde, welche Ergebnisse vorliegen und welche Prüfungen fehlen oder blockieren. |
| **6. Pull Request und Review** | Die Änderung wird zur Überprüfung bereitgestellt. | Review und Prüfergebnisse in Bezug auf den konkreten Änderungsstand. |
| **7. CI und Übernahme** | Das SCM berücksichtigt die geltenden Branchschutz- und Mergebedingungen. | Welche Entscheidung getroffen wurde und welcher Git-Stand tatsächlich übernommen wurde. |
| **8. Nachvollziehbarkeit** | Die zugehörigen Ergebnisse können später untersucht werden. | Auftrag, Arbeitsschritte, Nachweise, Freigaben und gegebenenfalls den Grund für eine Blockade. |

Die genaue Reihenfolge, Automatisierung und Freigabepflicht hängen vom gewählten Workflowprofil ab. Nicht jeder externe Kandidat durchläuft automatisch denselben Ablauf wie der Referenz-Worker.

Die Projekt-CI startet nach den Regeln des Repositorys. Im Profil `standard` löst der erstellte Pull Request das Produktreview aus. Die Nachweise entstehen während der einzelnen Stationen. [Referenzablauf][ablauf] · [Standardprofil][profil]

<details>
<summary>Produktaufnahme ansehen · Anforderungen und erlaubte Dateien im Gitea-Issue</summary>

![Gitea-Issue zur Bestenliste mit erwarteter Sortierung, Regressionstest und ausdrücklich erlaubten Dateien](../../../docs/images/product-captures/gitea-issue-request.png)

*Realer Auftrag aus einem früheren Gitea-Projekt. Der Auftrag beschreibt sowohl das Verhalten bei Punktgleichheit als auch die erlaubten Dateien. An diesen Angaben können Planung und Prüfung ansetzen.* [Herkunft der SCM-Aufnahme](../workflows/quellen/readme.md#reale-scm-aufnahmen-des-änderungsablaufs)

</details>

### Beispiel einer menschlichen Planfreigabe

<details>
<summary>Produktaufnahme ansehen · Angenommene Planfreigabe im Dashboard</summary>

![Dashboardkarte mit angenommener menschlicher Planfreigabe, zugehörigem Plankommentar und Vertragskennung](../../../docs/images/product-captures/approval-positive-2026-10-19.png)

*Reale Dashboardaufnahme vom 19. Oktober 2026. Die Anzeige bestätigt die angenommene Freigabe des bezeichneten Plans. Die Prüfung des später entstandenen Codes ist davon getrennt.*

</details>

Bei einem Gitea-basierten Standardablauf kann ein berechtigter Mensch beispielsweise den aktuellen Plan im Issue prüfen und bei vorhandenem `status:plan` das Label `status:approved` setzen. S.A.M.U.E.L. verarbeitet das authentisierte Ereignis unter den geltenden Freigaberegeln und zeigt den Status im Dashboard an.

Maßgeblich sind die authentisierte Handlung, die Berechtigung des Akteurs und die Bindung an diesen Plan. Ein sichtbares Label allein belegt die Freigabe nicht. [Freigabestatus und Herkunft der Aufnahme][freigabekarte]

**Die Freigabe eines Plans ist noch keine Freigabe des später entstandenen Codes.** Dessen Prüfungen und Entscheidungen folgen anschließend.

---

## 3. Funktionen und Features auf einen Blick

S.A.M.U.E.L. bietet Funktionen für die gesamte Änderungskette – von der Planung über die Codebearbeitung und Qualitätssicherung bis zu Audit, Konfiguration und Wiederaufnahme.

Die [Funktionsübersicht](features.md) erschließt alle Fähigkeiten und führt direkt zur jeweiligen Erklärung, etwa zum [aufgabenbezogenen LLM-Routing](llm-routing.md#für-jede-aufgabe-ein-passendes-modell), zu den [Prüfungen vor dem Pull Request](checks.md#was-die-13-internen-gates-entscheiden) und zum [Self-Mode](self-mode.md#vom-auftrag-zum-änderungskandidaten).

**Die Verfügbarkeit einzelner Funktionen hängt von Konfiguration, Workflowprofil, Zugriffsrechten und teilweise einer noch ausstehenden betrieblichen Qualifikation ab.** Der Funktionsumfang ist deshalb nicht gleichbedeutend mit einer pauschalen Zusage für jeden Betriebsfall.

Die beiden folgenden Beispiele zeigen, wie die Funktionen zusammenwirken. Vollständige Parameter und technische Verträge bleiben in den jeweiligen Fachreferenzen.

---

<a id="4-praxisbeispiel-eine-zahlung-zwei-benachrichtigungen"></a>

## 4. Beispielauftrag · Eine Zahlung, zwei Bestätigungen

*Fiktiver Auftrag im Standardprofil.*

### Das Problem

Ein Kunde bezahlt in einer App und klickt erneut, weil die Bestätigung auf sich warten lässt. Beim Zahlungsdienst findet das Team eine Zahlung, in der Buchungsanwendung zwei Buchungen. Nach einer Zeitüberschreitung hatte der Dienst dieselbe Bestätigung erneut zugestellt. Eine echte zweite Zahlung muss die App weiterhin buchen.

### Wie S.A.M.U.E.L. den Ablauf begleitet

Im Issue klärt das Team, woran die Anwendung dieselbe Zahlung erkennt. Daraus ergeben sich zwei Testfälle: Zwei Bestätigungen mit derselben Zahlungskennung sollen eine Buchung auslösen, zwei unterschiedliche Kennungen zwei Buchungen. Eine berechtigte Person gibt den Plan frei. Ändert sich die Planungsgrundlage wesentlich, ist eine neue Entscheidung erforderlich.

Wie der Referenz-Worker die Buchungsfunktion findet, wie die Tests am geänderten Code laufen und wie das Team die sichtbaren Buchungen für diesen Stand fachlich abnimmt, zeigt der [Beispielauftrag in der Funktionsübersicht](features.md#auftrag-erfassen-und-starten).

### Was anschließend nachvollziehbar ist

Das Team kann vom übernommenen Commit zum Pull Request, den Prüfungen und der Planfreigabe im Issue zurückgehen. Bleibt die Änderung blockiert, lässt sich der Grund am jeweiligen Schritt untersuchen. Maßgeblich für die Übernahme ist der im Git-System bestätigte Merge. Die Nachweise beziehen sich auf die vereinbarte Softwareänderung. [Review und Merge im Beispiel](features.md#review-audit-und-nachvollziehbarkeit)

---

## 5. Praxisbeispiel: Bibliotheksmigration mit externem Sicherheitsscanner

*Illustratives Szenario zur Zusammenarbeit mit externen Werkzeugen.*

Ein Unternehmen muss eine verwendete Softwarebibliothek ersetzen. Die neue Version enthält relevante Änderungen und darf die Verarbeitung älterer Konfigurationsdateien nicht beschädigen.

Mehrere Beteiligte prüfen unterschiedliche Aspekte:

- Das **Entwicklungsteam** erstellt die Änderung und einen Regressionstest.
- Die **Projekt-CI** führt den Test aus.
- Ein **externer Sicherheitsscanner** untersucht die neue Abhängigkeit.
- Das **Security-Team** beurteilt den Scannerbericht.
- Eine berechtigte Person bestätigt die vorgesehene fachliche oder sicherheitsbezogene Abnahme.
- Das **SCM** verwaltet den Pull Request und erzwingt die konfigurierten Mergebedingungen.

### Welche Rolle übernimmt S.A.M.U.E.L.?

S.A.M.U.E.L. verbindet den Auftrag, den freigegebenen Plan und den vorgelegten Änderungskandidaten mit den dafür tatsächlich verfügbaren Prüf- und Freigabenachweisen.

Der vorhandene Gitea-Actions-Anschluss kann beispielsweise einen CI-Lauf, dessen Jobstatus und den betreffenden Commit einordnen.

**Der grüne CI-Status ersetzt jedoch nicht den Scannerbericht.** Die fachlichen Einzelbefunde verbleiben beim Sicherheitsscanner und müssen über den dafür vorgesehenen Fach- beziehungsweise Freigabeprozess beurteilt werden.

Eine menschliche Abnahme kann dokumentieren, dass die zuständige Person das vereinbarte Kriterium für den konkreten Änderungsstand bestätigt hat.

Ändert sich anschließend die Datei mit den festgelegten Abhängigkeitsversionen, bleiben Testergebnis und Bestätigung an ihren ursprünglichen Commit gebunden. Für den neuen Stand muss der passende Nachweis vorliegen.

Damit ist erkennbar, **welche Aussagen technisch beobachtet wurden, welche einem Änderungsstand zugeordnet werden konnten und welche als verbindlicher Nachweis gelten**.

Ein eigener Anschluss für beauftragte externe Prüfungen mit kriteriumsbezogenen Ergebnissen ist vorhanden, aber standardmäßig deaktiviert und betrieblich noch nicht qualifiziert. Er darf daher nicht als bereits allgemein verfügbarer Pflichtprüfpfad dargestellt werden.

---

## 6. Ein abgeschlossenes Ergebnis im Dashboard

Nach der Übernahme zeigt die Workflowansicht, welche Schritte der Auftrag durchlaufen hat. Beim abgebildeten Lauf waren Gates, Pull Request und Review abgeschlossen. Ein Reparaturversuch war nicht erforderlich.

<details>
<summary>Produktaufnahme ansehen · Abgeschlossene und übersprungene Schritte</summary>

![Workflowansicht mit abgeschlossenen Schritten für Gates, PR und Review sowie nicht ausgeführtem Healing](../../../docs/images/product-captures/workflow-merged-stages-2026-10-19.png)

*Reale Abschlussansicht eines dokumentierten Workflows. Sie stammt aus demselben realen Lauf wie die Freigabekarte. Die Anzeige unterscheidet abgeschlossene Schritte von einem nicht erforderlichen Healing-Versuch.* [Herkunft der Abschlussansicht][abschlussbild]

</details>

## 7. Aktueller Produktstand und Grenzen

[Produktstand, offene Nachweise und Roadmap](status.md)

S.A.M.U.E.L. befindet sich in der **internen Alpha-Entwicklung**. Die bestehenden Nachweise beziehen sich auf eigene Testinstallationen und konkret geprüfte Produktstände.

Bereits dokumentiert sind unter anderem vollständige Referenzabläufe mit Planung, menschlicher Freigabe, Codebearbeitung, Prüfungen, Pull Request, CI, Review und Merge sowie getrennte negative Kontrollfälle.

Der **reale Ranglistenlauf** dokumentiert die geprüfte Änderung an einer Ranglisten-API. Zum Nachweis gehören unter anderem die konkrete Planfreigabe, Tests, menschliche Bestätigung und der tatsächliche Merge. Ein getrennter Kontrollfall zeigt die Ablehnung bei roter Pflicht-CI. [Belegter Lauf und Kontrollfall][betrieb]

Nicht jede implementierte Schnittstelle ist automatisch für jeden Betriebsfall qualifiziert.

Besonders zu unterscheiden sind:

- **Implementiert:** Eine Funktion ist technisch vorhanden.
- **Bedingt nutzbar:** Ihre Verwendung setzt bestimmte Rechte, Konfigurationen oder Umgebungen voraus.
- **Vorbereitet:** Die technische Grundlage existiert, aber produktive Aktivierung oder Qualifikation fehlt.
- **Betrieblich belegt:** Eine konkrete Funktion wurde unter dokumentierten Bedingungen tatsächlich erfolgreich ausgeführt.

Die Nachweisreichweite externer Scanner, die allgemeine Steuerung fremder Worker und bestimmte Ausführungs- und Isolationsfähigkeiten sind daher nicht pauschal als vollständig verfügbar einzuordnen.

Ebenso liegen noch keine allgemein übertragbaren Vergleichsmessungen darüber vor, wie stark S.A.M.U.E.L. Tokenverbrauch, Reviewaufwand oder Nacharbeit reduziert.

[Wirksamkeitsmatrix][wirkung] · [Produktnutzen und offene Vergleiche][nutzen] · [Welche Funktionen sind eingeschaltet?][features]

**Die Stärke von S.A.M.U.E.L. liegt in der nachvollziehbaren Verbindung der tatsächlich vorhandenen Informationen, Prüfungen und Entscheidungen – nicht in einem unbelegten Versprechen vollständiger Fehlerfreiheit.**

---

## 8. Weiterführende Dokumentation

Die weiteren Dokumentationsbereiche vertiefen die jeweiligen Aufgaben:

| Bereich | Inhalt |
|---|---|
| [Erste Schritte](../getting-started/index.md) | Installation, Einrichtung und erster Workflow |
| [Aufträge bearbeiten](../workflows/index.md) | Planung, Freigaben, Reviews und Arbeit mit laufenden Aufträgen |
| [Einrichten und betreiben](../operations/index.md) | Konfiguration, Modellzugänge, Benutzer, Diagnose und Wiederherstellung |
| [Prüfungen und Nachweise](../assurance/index.md) | Gates, Sicherheitsprüfungen, Audit, Evidence und Wirksamkeit |
| [Technische Referenz](../reference/index.md) | CLI, API, Statuswerte, Konfigurationsschlüssel und technische Verträge |
| [Integrieren und entwickeln](../development/index.md) | Architektur, Adapter, Erweiterungen und Entwicklungsprozesse |
| [Glossar](../glossary.md) | Fachbegriffe und Produktbezeichnungen |
| [Funktionsindex](../reference/functions.md) | Gezielter Einstieg über einzelne Funktionen |

Die fachlichen Ausgangspunkte bilden weiterhin die [README][readme], das [Manifest][manifest], die [technische README](../reference/quellen/readme-technical.md) und der [technische Überblick][technik]. Die relativen Quellenlinks öffnen den jeweiligen Checkout. Die verknüpften Produktquellen beschreiben das Release **v2.0.0a61**. Die Bedienreferenzen führen zur [Kommandozeile][cli] und zur [HTTP-API][api].

Die neue Dokumentation wird schrittweise aus diesen Quellen aufgebaut. Bis zur abschließenden Umschaltung bleibt der bisherige Dokumentationsbestand maßgeblich.

[readme]: quellen/readme.md
[nutzen]: quellen/product-value-and-evidence.md
[betrieb]: quellen/current-product-status.md#alpha-testrelease-v200a39
[manifest]: quellen/manifesto.md
[technik]: ../development/quellen/technical-overview.md
[wirkung]: ../assurance/quellen/capability-matrix.md
[profil]: profiles.md
[grenze]: ../development/quellen/0678-product-boundary-and-integration-profile.md
[features]: ../operations/feature-flags.md
[cli]: ../reference/quellen/readme-technical.md#16-cli-reference
[api]: ../reference/quellen/readme-technical.md#18-api-endpoints
[ablauf]: ../development/quellen/technical-overview.md#ein-konkreter-ablauf
[freigabekarte]: ../operations/quellen/dashboard.md#reale-freigabekarten-aus-der-abnahme-vom-19102026
[abschlussbild]: ../operations/quellen/dashboard.md#reale-abschlussansicht-des-positiven-freigabefalls

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#samuel-verstehen) |
