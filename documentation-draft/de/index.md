# S.A.M.U.E.L.

_(**S**ystem for **A**uditable **M**odifications **U**sing **E**vidence **L**inks)_  
*System für überprüfbare Softwareänderungen mit verknüpften Nachweisen*

<!-- Pfadanzeige -->
**S.A.M.U.E.L. · Produktdokumentation**
<!-- /Pfadanzeige -->

[Änderungen in a60 und a61](overview/features.md#was-sich-für-den-betrieb-seit-a59-ändert) · [Einstieg nach Aufgabe](#einstieg-nach-aufgabe)

S.A.M.U.E.L. macht Softwareänderungen nachvollziehbar – von der ersten Formulierung eines Auftrags bis zur Entscheidung, ob die Änderung in Gitea oder GitHub übernommen werden kann. Teams sehen, was geändert werden sollte, welcher Code tatsächlich geprüft wurde, welche Ergebnisse interne und externe Werkzeuge geliefert haben und warum die Änderung freigegeben oder blockiert wurde. So bleibt der Änderungsprozess transparent und auditierbar: Prüfergebnisse und Freigabeentscheidungen lassen sich dem jeweiligen Code-Stand zuordnen und bis zum ursprünglichen Auftrag zurückverfolgen.

**Beispielauftrag · Eine Zahlung, zwei Bestätigungen.** Ein Kunde bezahlt einmal. Nach einer Zeitüberschreitung schickt der Zahlungsdienst dieselbe Bestätigung erneut, und die App verbucht die Zahlung zweimal. Das Team will diese Doppelbuchung verhindern und eine echte zweite Zahlung weiterhin erfassen. Die [Funktionsübersicht](overview/features.md) begleitet diesen fiktiven Auftrag vom Issue bis zum Merge.

## Wofür S.A.M.U.E.L. steht (Manifest)

S.A.M.U.E.L. ist kein allgemeiner Coding-Agent und baut bestehende Prüfwerkzeuge nicht nach. Es verknüpft ihre Ergebnisse mit dem geprüften Commit und den geltenden Regeln. So wird sichtbar, was eine Freigabe oder Blockade begründet und was die Prüfungen nicht belegen. 
Mehr dazu im [S.A.M.U.E.L.-Manifest](overview/quellen/manifesto.md).

<a id="hinweis-zur-alpha-version"></a>

> **Wichtiger Hinweis zur Alpha-Version**
>
> S.A.M.U.E.L. wird intern getestet und weiterentwickelt. Funktionen können sich noch ändern. Der [Produktstatus](overview/quellen/current-product-status.md) beschreibt, was bereits nutzbar ist. Die [Übersicht der geprüften Funktionen](assurance/quellen/capability-matrix.md) zeigt, welche Funktionen getestet wurden und unter welchen Bedingungen.
>
> Für **v2.0.0a61** den Installer aus dem GitHub-Release auf einem frischen Linux/amd64-Docker-Host ausführen. [Installationsanleitung](getting-started/install.md#öffentliche-alpha-auf-einem-docker-host-installieren)

<a id="drei-leserwege-ausprobieren"></a>

## Einstieg nach Aufgabe

- **[Hauptfunktionen kennenlernen](overview/features.md)** – Welche Aufgabe übernehmen Team, Referenz-Worker und Prüfwerkzeuge beim Zahlungsauftrag? Für die Einordnung des Produkts bietet [S.A.M.U.E.L. verstehen](overview/index.md) einen zusammenhängenden Überblick.
- **[Installieren und den ersten Auftrag bearbeiten](getting-started/index.md)** – Hier beginnt der geführte Leseweg. Er führt von der ersten Anmeldung über die Einrichtung des Projekts zum ersten Auftrag und seinen Prüfergebnissen. Am Ende jeder Station steht der nächste Schritt mit Namen.
- **[Eine Installation betreiben](operations/index.md)** – Modellrouten, Zeitfenster und Kosten verwalten, den Dienst überwachen und den Betriebszustand wiederherstellen.
- **[Entwicklerdokumentation](development/index.md)** – Einen Adapter anbinden, ein Ereignis klassifizieren oder im Modulverzeichnis Parameter und Datenübergaben nachschlagen.

<a id="themenbereiche"></a>

## Die sieben Bereiche des Handbuchs

| Einstieg | Leserfrage |
| --- | --- |
| [Verstehen](overview/index.md) | Was leistet S.A.M.U.E.L., welche Aufgabe übernimmt der Referenz-Worker und wer entscheidet über Änderungen? |
| [Erste Schritte](getting-started/index.md) | Wie gelange ich von den Installationsvoraussetzungen zum Ergebnis meines ersten Auftrags? |
| [Aufträge bearbeiten](workflows/index.md) | Welche Handlung steht bei meinem Issue, Plan oder Pull Request als Nächstes an? |
| [Einrichten und betreiben](operations/index.md) | Wie ändere ich eine Einstellung, untersuche eine Störung oder stelle eine Instanz wieder her? |
| [Prüfungen und Nachweise](assurance/index.md) | Was wurde für welchen Änderungsstand geprüft und welche Entscheidung trägt der Nachweis? |
| [Technische Referenz](reference/index.md) | Wo finde ich einen Befehl, ein Feld, einen Zustand oder einen Vertrag? |
| [Integrieren und entwickeln](development/index.md) | Wo schließe ich ein externes System an oder steige für einen Entwicklungsbeitrag in den Code ein? |

## Wie S.A.M.U.E.L. technisch funktioniert

Der Referenz-Worker erstellt den Plan und bearbeitet nach der Freigabe den Code. Der Governance-Core prüft, ob die Änderung im erlaubten Umfang liegt und die für diesen Commit vorgeschriebenen Nachweise vorliegen. Im Standardablauf folgen dann Pull Request und Review. Die Übernahme hängt auch von der Projekt-CI und den Regeln des Zielbranches ab.

<details>
<summary>Ablaufdiagramm ansehen · Vom Issue zur Mergeentscheidung</summary>

```mermaid
flowchart TD
    I["Issue im SCM"] -->|IssueReady| P["1 · Planung im Referenz-Worker"]
    P -->|PlanApproved| U["2 · Umsetzung im Referenz-Worker"]
    U -->|CodeGenerated| G["3 · PR-Gates im Core"]
    G -->|Pflichtprüfungen bestanden| S["Pull Request im SCM anlegen"]
    S -->|PRCreated| R["4 · Review des geprüften Stands"]
    R -->|bestanden| M["Merge-Entscheidung möglich"]
    R -->|blockiert oder unbestimmt| B["Kein Merge"]
```

</details>

Die [technische Pipeline-Übersicht](workflows/quellen/readme.md#pipeline-übersicht) erläutert die Ereignisse, Blockaden und Wiederanlaufwege. Die [technische Ablaufreferenz](workflows/quellen/readme.md#end-to-end-ablauf-authority-und-sichtbarkeit) nennt für jede Station Eingaben, Prüfregeln und Ergebnis. Die [Architekturerklärung](development/architecture.md) ordnet sie Core, Worker und externen Systemen zu. Für einen [extern erstellten Commit](overview/external-evidence.md#einen-externen-kandidaten-bewerten) gilt ein eigener Prüfweg.

**Einen echten Auftrag nachlesen.** Der [dokumentierte Ranglistenlauf](getting-started/first-run.md#praxisdurchlauf-im-testprojekt-die-position-in-der-rangliste-anzeigen) zeigt einen tatsächlich übernommenen Auftrag. Das [zugehörige Prüfprotokoll](assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf) verfolgt den Merge zurück zur Freigabe.

## Direkt nachschlagen

- [Glossar](glossary.md) – einen Fachbegriff oder eine Anzeige einordnen.
- [Funktionsübersicht](overview/features.md) – alle Fähigkeiten mit direktem Einstieg in ihre Erklärung.
- [Funktionsindex](reference/functions.md) – über einen Funktionsnamen zum zuständigen Fachthema gelangen.

## Projektentwicklung und Archiv

[Wie S.A.M.U.E.L. entwickelt wird und wie man mitwirken kann](projektentwicklung/index.md) – vom ersten Beitrag bis zur neuen Version.

<a id="archiv-und-entwicklungshistorie"></a>

[Archiv und Entwicklungshistorie](engineering/index.md) – die Entscheidung zur Einzelprojektinstallation und ihr Hintergrund.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  | [Weiter · Erste Schritte](getting-started/index.md) |
| :--- | ---: |
|  | [Nach oben](#samuel) |
