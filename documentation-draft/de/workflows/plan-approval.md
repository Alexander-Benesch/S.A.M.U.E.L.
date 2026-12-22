# Plan freigeben und fachliche Kriterien abnehmen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Aufträge bearbeiten](index.md) → **Plan freigeben und fachliche Kriterien abnehmen**
<!-- /Pfadanzeige -->

Die Zustimmung zum Lösungsweg erlaubt die geplante Bearbeitung. Eine spätere fachliche Bestätigung beurteilt das Ergebnis für einen bestimmten Commit.

## Rückfragen und Planfassung

Den aktuellen Plankommentar im Issue öffnen. Ist eine Anforderung mehrdeutig, beantwortet eine berechtigte Person die Frage im vorgesehenen Klärungsdialog. Ändern sich das Issue, die Antwort oder der Ausgangscommit, kann S.A.M.U.E.L. die Umsetzung anhalten.

> **Im Zahlungsbeispiel** erklärt das Team, dass die Zahlungskennung bei erneuter Zustellung gleich bleibt. Vor der Freigabe prüft es, ob der Plan die Buchungslogik und ihre Tests als erlaubten Umfang nennt und für **beide** Zahlungsfälle einen passenden Test vorsieht. [Wie die Antwort zur Planfassung gehört](quellen/pipeline-planning.md)

## Wenn „Bestand prüfen“ im Plan steht

Zähle die Kriterien ab eins. Der Suchtext an der angegebenen Position kommt
bereits in einer gelesenen Ausgangsdatei vor. Prüfe, welche Wirkung noch
fehlt. Ein Button kann beispielsweise schon beschriftet sein, während der
Klick noch nichts auslöst. Ist die Gestaltung bereits richtig, darf ein
Stylesheet im erlaubten Umfang unverändert bleiben. Ein `[DIFF]` für diese
Datei würde dagegen eine Änderung verlangen.

Schreibe den Auftrag außerhalb eines Codeblocks oder Zitats. Steht dort
zum Beispiel eine alte Checkliste mit `[DIFF] old.py`, macht das die Datei
noch nicht zum Änderungsziel. Soll sie wirklich geändert werden, benenne
das im Auftrag und prüfe es im neuen Plan.

Gib den Plan erst frei, wenn jede verlangte Dateiänderung nötig und jede
Wirkung prüfbar ist. Kläre Widersprüche im Issue und fordere bei Bedarf
eine neue Planung an. Kontrolliere die Kriterien der neuen Planfassung.
Die spätere Prüfung am konkreten Commit bleibt erforderlich.

Wenn die Planung „ohne belegte Scope-Erweiterung“ meldet, prüfe, ob
zusätzliche Pfade benötigt werden. Lass bei einer unnötigen Erweiterung
einen Plan mit `Architecture-Expansion: disabled` erstellen. Andernfalls
muss der Betreiber die Rollen und Erweiterungsregeln in `architecture.json`
prüfen. Vergleiche im neuen Plan die erlaubten Pfade und die DIFF-Aufgaben
mit dem Issue, bevor du diese Fassung freigibst.

## Plan freigeben

Sobald der Plankommentar vorliegt, prüft die berechtigte Person diese Fassung im Issue. Sind Umfang und Kriterien richtig, stehen je nach Einrichtung zwei Wege zur Verfügung.

- **Freigabe per Label.** Einen aktiven Watch-Scan oder den eingerichteten Label-Webhook sicherstellen. Das Planlabel `status:plan` abwarten und dann am Issue `status:approved` setzen.
- **Freigabe per Kommentar.** Nach Veröffentlichung des Plans genau `ok` oder `/approve` kommentieren. Dieser Weg setzt voraus, dass der eingerichtete Webhook das signierte Ereignis an S.A.M.U.E.L. zustellt.

Anschließend im Dashboard unter **Workflow** kontrollieren, ob die Freigabe für den aktuellen Plan angenommen wurde. Ist dort nur das Ereignis sichtbar oder steht *Nicht übernommen*, den angezeigten Grund lesen. Ein noch vorhandenes Label allein zeigt nicht, wer welchen Plan freigegeben hat. Nur dann erneut setzen, wenn die angezeigte Handlungsempfehlung dazu auffordert. [Freigabestatus und Originalaufnahmen](../operations/quellen/dashboard.md#reale-freigabekarten-aus-der-abnahme-vom-19102026)

## Manuelles Kriterium abnehmen

Mit der angenommenen Planfreigabe beginnt im Standardablauf die Umsetzung. Die fachliche Abnahme steht erst an, wenn ein Commit vorliegt und der Plan ein manuelles Kriterium verlangt. Beim Zahlungsauftrag kontrolliert die zuständige Person an diesem Stand die sichtbaren Buchungen für beide Fälle.

Wartet der aktive Versuch ausschließlich auf die manuelle Abnahme, findest du im Issue den Befehl für jedes offene Pflichtkriterium. Bei `(failed, manual_pending)` sperrt zusätzlich ein automatisches Kriterium. Dann ist kein Abnahmebefehl vorgesehen. Zuerst den [Einzelbefund prüfen](stopp.md). Geprüften Head, Vertrag, Kriterium und fachliches Ergebnis vergleichen. Als zulässiger menschlicher SCM-Akteur den für **diesen Stand** ausgegebenen Kommentar unverändert verwenden. Das Format lautet:

```text
/samuel accept AC-<16-hex> --contract sha256:<64-hex> --head <vollständige-commit-id>
```

Erst ab dem ausgewiesenen Wartepunkt für jedes geprüfte Pflichtkriterium einen eigenen Kommentar ohne Zusatztext senden. Ein Sammelkommentar passt zu keinem Einzelbefehl. Die Person muss ein anderes SCM-Konto als der Verfasser des Plans verwenden. Watch setzt die Prüfung erst fort, wenn alle erforderlichen Nachweise vorliegen. Im erneuten Prüfergebnis kontrollieren, ob das Kriterium als `passed` für denselben Vertrag und Head vorliegt. Ein neuer Commit oder Ersatzplan braucht eine passende eigene Entscheidung. [Kriterienarten](../assurance/acceptance.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Auftrag anlegen und starten](run.md) | [Weiter · Änderung prüfen und über die Übernahme entscheiden](review.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#plan-freigeben-und-fachliche-kriterien-abnehmen) |
