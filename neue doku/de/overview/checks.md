# Wie Gates einen Änderungsvorschlag prüfen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Wie Gates einen Änderungsvorschlag prüfen**
<!-- /Pfadanzeige -->

Zwei Tests können bestätigen, dass eine Zahlung nach einer wiederholten Meldung nur einmal gebucht wird. Trotzdem könnte der Worker neben der Buchungslogik eine Datei geändert haben, die der Plan gar nicht freigegeben hat. Ein Verhaltenstest würde das nicht unbedingt erkennen. Dafür gibt es eine eigene Prüfung des Dateiumfangs.

Solche Prüfungen heißen in S.A.M.U.E.L. **Gates**. Jedes Gate beantwortet eine bestimmte Frage zum vorgelegten Code. Welcher Befund die Weitergabe an den Pull Request sperrt, bestimmt das für den Auftrag geltende Prüfprofil.

## Was die 13 internen Gates entscheiden

**13 interne PR-Gates** beurteilen drei Fragen: Ist der Kandidat für den geplanten Auftrag bestimmt? Bleibt die Änderung innerhalb der vereinbarten Grenzen? Tragen die verfügbaren Ergebnisse eine Entscheidung über diesen Stand? Die Prüfungen untersuchen dazu folgende Eigenschaften:

| Gate | Welche Frage beantwortet es? |
| --- | --- |
| 1 · `BranchGuard` | Ist ein Arbeitsbranch angegeben, der weder `main` noch `master` heißt? Der native Branchschutz bleibt beim SCM. |
| 2 · `PlanComment` | Liegt ein hinreichend langer Plankommentar vor? Die menschliche Zustimmung wird separat geprüft. |
| 3 · `MetadataBlock` | Enthält der Plan den erwarteten Metadatenmarker? Ein Treffer allein bestätigt dessen Herkunft nicht. |
| 5 · `DiffNotEmpty` | Unterscheiden sich Basis und Kandidat überhaupt? Ein leerer Diff liefert keine Codeänderung zur Prüfung. |
| 6 · `SelfConsistency` | Tauchen geplante Dateinamen in der Änderung auf? Dieser experimentelle Namensvergleich kann Auffälligkeiten melden. |
| 7 · `ForbiddenPathGuard` | Sind geschützte Pfade betroffen? Ohne konfigurierte Pfadrisikoprüfung greift der eingebaute Schutz für sensible Pfade. |
| 7b · `ContractScope` | Ist jeder tatsächlich geänderte Pfad vom freigegebenen Plan gedeckt? |
| 8 · `SliceGate` | Überschreitet ein neu hinzugefügter Python-`from`-Import eine überwachte Grenze zwischen Fachkomponenten? |
| 9 · `PythonSyntax` | Kann Python die geänderten Python-Dateien des Kandidaten parsen? Dieser Befund betrifft die Syntax. |
| 11 · `ACVerification` | Liegt für die vereinbarten Akzeptanzkriterien passende Evidence für diesen Kandidaten, Vertrag und diese Policy vor? |
| 12 · `AcceptanceReadiness` | Sind die Kriteriennachweise vollständig? Die Anzeige fasst die Ergebnisse zusammen, ohne die Tests erneut auszuführen. |
| 13a · `BranchFreshness` | Wie weit liegt der Arbeitsbranch gegenüber der gebundenen Basis zurück? Ein großer Abstand kann eine erneute Prüfung der Basis nahelegen. |
| 13b · `DestructiveDiff` | Überwiegen Löschungen im Diff ungewöhnlich stark? Die Prüfung kann einen unbeabsichtigt destruktiven Kandidaten stoppen. |

Gate 11 prüft, ob die Nachweise zu Kandidat, Vertrag und Prüfregeln passen. Gate 12 fasst die Vollständigkeit für die Freigabe zusammen. Ein fehlender Testnachweis bleibt damit auch dann offen, wenn Syntax und Dateiumfang bereits geprüft sind. Welche Prüfung im jeweiligen Profil verpflichtend ist, zeigt die [Einzelübersicht nach Gate und Profil](../assurance/gates.md#interne-gates).

### Den tatsächlichen Änderungsumfang prüfen

Im fiktiven Zahlungsauftrag kann der Plan Änderungen am Buchungsmodul und an dessen Tests erlauben. Gate 7b vergleicht jeden tatsächlich geänderten Pfad mit dem freigegebenen Umfang. Eine zusätzliche Änderung an der Projektkonfiguration kann den Kandidaten blockieren, selbst wenn der geplante Modulname ebenfalls im Diff vorkommt. Gate 6 liefert nur diesen gröberen Namensabgleich.

## Prüfadapter und Wirkung

**Vier zusätzliche Prüfadapter** ergänzen den statischen Vorlauf:

- Erkennung definierter Geheimnismuster im hinzugefügten Code.
- Konfigurierbare Risikobewertung geänderter Dateipfade.
- Hinweise auf nicht auflösbare Python-Importe.
- Hinweise auf geänderte Python-Dateien ohne Treffer in einem optional vorhandenen Coverage-Bericht.

Der Pfadprüfer bewertet konfigurierte Pfade als blockierend oder warnend. Der Importadapter meldet mögliche Auflösungsprobleme bei Python-Modulen. Der Coverage-Adapter sucht die geänderte Datei im bereitgestellten Abdeckungsbericht. Diese beiden Hinweise dienen der Untersuchung; sie führen keinen Test aus.

Je nach Prüfung und aktivem Profil kann ein Ergebnis **blockieren, warnen oder lediglich informieren**.

### Sicherheitsbefunde und übersprungene Tests

Das Prüfprotokoll unterscheidet blockierende Befunde, Warnungen und rein informative Ergebnisse.

Scheitert eine Pflichtprüfung im statischen Vorlauf, bleiben nachgelagerte Tests als übersprungen sichtbar. Der Secret-Scan untersucht die hinzugefügten Zeilen des gebundenen Diffs. Er kann bei einem erkannten privaten Schlüssel blockieren, während schwächere Muster nur warnen. Ein Treffer im Coverage-Bericht besagt nur, dass die Datei erfasst wurde. Ob der Test die geänderte Zeile ausgeführt hat, bleibt offen.

Ein erfolgreiches Gate bestätigt nur die konkret geprüfte Eigenschaft. Die Syntaxprüfung einer Python-Datei ist beispielsweise kein vollständiger Sicherheitsscan.

Ein Befund kann ein Sicherheitsereignis auslösen und einer OWASP-Risikokategorie zugeordnet werden. Für die fachliche Beurteilung sind das auslösende Muster, der geprüfte Diff und die Wirkung der Regel entscheidend. [Sicherheitsereignisse im Dashboard untersuchen](dashboard.md#sicherheit-und-compliance-untersuchen)

### Riskante Aufträge und Git-Aktionen

Vor der Planung können verdächtige Textmuster im Issue ein Risikosignal auslösen. Der Worker kennzeichnet unvertrauenswürdige Inhalte in Modellanweisungen. Beides unterstützt die Beurteilung des Eingangs. Für eigene Git-Aufrufe sperrt der Core unter anderem Force-Push und Hard-Reset. Aktionen anderer Git-Benutzer unterliegen den Rechten und Regeln des SCM.

Für umfassendere statische Anwendungssicherheitsanalysen (*SAST*) sind entsprechend geeignete Fachwerkzeuge erforderlich.

[PR-Gates und Profilwirkung](../reference/quellen/readme-technical.md#9-pr-gates-13) · [Weitere Prüfadapter](../workflows/quellen/pipeline-pr-gates.md#external-gates-im-detail)

## Ein blockierter Vorschlag

Steht beim Test „übersprungen“, lohnt sich der Blick auf den ersten blockierenden Befund. Hat der statische Vorlauf bereits einen unerlaubten Pfad gemeldet, kam es für diesen Kandidaten gar nicht zur Testausführung. Das Team kann die zusätzliche Änderung herausnehmen oder einen erweiterten Plan zur Freigabe vorlegen. Ein grüner Test für den früheren Commit erklärt den neuen Stand nicht.

## Anwendung und Referenz

[Alle Gates und Prüfadapter nachschlagen](../assurance/gates.md) · [Funktionsübersicht](features.md)

[Technisch vertiefen · Einen eigenen Prüfadapter implementieren](../development/extensions.md#einen-prüfadapter-ergänzen)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#wie-gates-einen-änderungsvorschlag-prüfen) |
