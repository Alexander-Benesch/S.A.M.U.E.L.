# Plan freigeben und fachliche Kriterien abnehmen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Aufträge bearbeiten](index.md) → **Plan freigeben und fachliche Kriterien abnehmen**
<!-- /Pfadanzeige -->

Die Zustimmung zum Lösungsweg erlaubt die geplante Bearbeitung. Eine spätere fachliche Bestätigung beurteilt das Ergebnis für einen bestimmten Commit.

## Rückfragen und Planfassung

Den aktuellen Plankommentar im Issue öffnen. Ist eine Anforderung mehrdeutig, beantwortet eine berechtigte Person die Frage im vorgesehenen Klärungsdialog. Ändern sich das Issue, die Antwort oder der Ausgangscommit, kann S.A.M.U.E.L. die Umsetzung anhalten.

> **Im Zahlungsbeispiel** erklärt das Team, dass die Zahlungskennung bei erneuter Zustellung gleich bleibt. Vor der Freigabe prüft es, ob der Plan die Buchungslogik und ihre Tests als erlaubten Umfang nennt und für **beide** Zahlungsfälle einen passenden Test vorsieht. [Wie die Antwort zur Planfassung gehört](quellen/pipeline-planning.md)

## Plan freigeben

Sobald der Plankommentar vorliegt, prüft die berechtigte Person diese Fassung im Issue. Sind Umfang und Kriterien richtig, stehen je nach Einrichtung zwei Wege zur Verfügung.

- **Freigabe per Label.** Das Planlabel `status:plan` abwarten und dann am Issue `status:approved` setzen.
- **Freigabe per Kommentar.** Nach Veröffentlichung des Plans genau `ok` oder `/approve` kommentieren. Dieser Weg setzt voraus, dass der eingerichtete Webhook das signierte Ereignis an S.A.M.U.E.L. zustellt.

Anschließend im Dashboard unter **Workflow** kontrollieren, ob die Freigabe für den aktuellen Plan angenommen wurde. Ist dort nur das Ereignis sichtbar oder steht *Nicht übernommen*, den angezeigten Grund lesen. Ein noch vorhandenes Label allein zeigt nicht, wer welchen Plan freigegeben hat. Nur dann erneut setzen, wenn die angezeigte Handlungsempfehlung dazu auffordert. [Freigabestatus und Originalaufnahmen](../operations/quellen/dashboard.md#reale-freigabekarten-aus-der-abnahme-vom-19102026)

## Manuelles Kriterium abnehmen

Mit der angenommenen Planfreigabe beginnt im Standardablauf die Umsetzung. Die fachliche Abnahme steht erst an, wenn ein Commit vorliegt und der Plan ein manuelles Kriterium verlangt. Beim Zahlungsauftrag kontrolliert die zuständige Person an diesem Stand die sichtbaren Buchungen für beide Fälle.

Bei `manual_pending` beschreibt das Issue das offene Kriterium und stellt den fertigen Abnahmebefehl bereit. Geprüften Head, Vertrag, Kriterium und fachliches Ergebnis vergleichen. Als zulässiger menschlicher SCM-Akteur den für **diesen Stand** ausgegebenen Kommentar unverändert verwenden. Das Format lautet:

```text
/samuel accept AC-<16-hex> --contract sha256:<64-hex> --head <vollständige-commit-id>
```

Der Kommentar muss nach dem Plan von einem anderen SCM-Akteur als dem Plan-Autor stammen. Im erneuten Prüfergebnis kontrollieren, ob das Kriterium als `passed` für denselben Vertrag und Head vorliegt. Ein neuer Commit oder Ersatzplan braucht eine passende eigene Entscheidung. [Kriterienarten](../assurance/acceptance.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

| [Zurück · Auftrag anlegen und starten](run.md) | [Weiter · Änderung prüfen und über die Übernahme entscheiden](review.md) |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#plan-freigeben-und-fachliche-kriterien-abnehmen) |
