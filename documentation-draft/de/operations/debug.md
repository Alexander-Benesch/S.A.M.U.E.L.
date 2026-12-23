# Fehlerbericht und DEBUG

[Handbuch](../index.md) → [Betrieb](index.md) → Fehlerbericht

**Wenn gerade etwas schiefgegangen ist**, öffne zuerst **Fehlerbericht**. Sichere den vorhandenen Ausschnitt vor einem Neustart. Bei einer offenen Buchung, einem Push oder einem unklaren Merge zuerst im Zielsystem prüfen, ob die Aktion bereits wirksam ist. Ein erneuter Versuch kann dieselbe Wirkung zweimal auslösen.

## Welche Ansicht hilft mir?

| Frage | Wo du nachsiehst | Grenze |
| --- | --- | --- |
| Kommt der Dienst überhaupt hoch? | Vom Installer genanntes Hostprotokoll und [Installation](../getting-started/install.md) | Vor der Initialisierung fehlen Systemdiagnosedaten. |
| Was ist mit dem Auftrag passiert? | **Workflow → Issue-Detail**, Issue, PR, [Audit](../overview/audit.md) | Planfreigabe, einzelnes Prüfergebnis und Merge sind getrennte Entscheidungen. |
| Ist die Projektumgebung einsatzbereit? | **Diagnose → Projekt erneut prüfen**, bei Bedarf **Modellzugänge live prüfen** | Eine erfolgreiche Zugangsprobe bestätigt keinen Auftrag. |
| Was genau meldet der Dienst? | **Probleme → Debug-Details** und **Logs** | Die erste Ansicht blendet Details ein, die zweite filtert Audit- und Freigabeereignisse. Beide lassen die Aufzeichnung unverändert. |
| An welcher Stelle endet der technische Ablauf? | **Fehlerbericht** für Befehle und Ergebnisse, zusätzlich DEBUG für eigene Python-Aufrufe | Der Auszug ist lokal und begrenzt. Ein fachlicher Nachweis muss gesondert geprüft werden. |

## Bericht sichern

1. Zeitpunkt mit Zeitzone, ausgelöste Handlung und betroffenen Dienst festhalten. **Fehlerbericht → Neu laden** setzt die Auswahl zurück.
2. Als **Operator**, **Auditor** oder **Administrator** unter **Versuch** die UTC-Zeit, Kennung und letzte Meldung vergleichen. Bei mehreren passenden Ausschnitten die Zuordnung offenlassen. Ein **Viewer** kann nur den Dienststand mit Revision und Stufe speichern. „Ohne Diagnoserecht enthält die Datei nur den Dienststand.“ ist dann erwartbar.
3. Vorschau einschließlich der letzten Zeile lesen. **Als Textdatei speichern** erzeugt `samuel-fehlerbericht.txt` aus genau der Vorschau. Die Anwendung versendet sie nicht. Die Datei enthält weder freie Logtexte noch Argumente, Rückgabewerte, Modellantworten oder Auditdaten.
4. Vor einer Weitergabe Empfänger und Inhalt prüfen. Separat den ausgelösten Schritt, Erwartung, Beobachtung, letzten bestätigten Stand, bekannte Außenwirkungen und offene Fragen ergänzen. Keine Zugangsdaten, fremden Inhalte oder unbereinigten Logs weitergeben.

**Wenn die Liste leer bleibt**, prüfe die wirksame Stufe, Dienstinstanz und Berechtigung. „Keine passenden Aufzeichnungen im aktuellen Ausschnitt.“ kann durch Rotation, eine nicht mehr enthaltene Kennung oder fehlende Aufzeichnung entstehen. „Systemprotokoll nicht verfügbar. Anmeldung und Dienst prüfen.“ zuerst über Anmeldung und Dienstzustand eingrenzen. Bei einem Schreib- oder Lesefehler die [SAM-Kennung](../reference/diagnosecodes.md) nachschlagen.

## Aufrufverfolgung einschalten und wieder beenden

1. Als Admin das bisherige Niveau und mögliche Startoption `--log-level` feststellen. Diese hat Vorrang vor `agent.log_level`. Standard ist `INFO`. Den Wechsel mit dem Betreiber abstimmen. Laufende Arbeit und offene externe Wirkungen vor einer Unterbrechung klären.
2. Unter **Einrichtung → Systemeinstellungen** `DEBUG` auswählen und speichern. Bei „Setup fehlgeschlagen“ den ersten gemeldeten Einrichtungsfehler klären. Erfolgreiches Speichern und wirksame Einstellung getrennt kontrollieren. Bei aktiver Hoststeuerung wechselt der Dienst automatisch zur Einrichtung und zurück. Auch nach einem Schreibfehler kann die Rückkehr beginnen. Erst Übergabe, Meldung und wirksame Stufe prüfen. Ohne automatische Übergabe den Dienst bei Bedarf auf dem regulären Betriebsweg neu starten.
3. Unter **Fehlerbericht** „Wirksam im Dashboard-Dienst“ mit `DEBUG` und „Aufrufverfolgung aktiv“ kontrollieren. Die Anzeige gilt für diesen Dienst. Ein separat gestarteter CLI-Prozess hat eine eigene Laufzeit. Bei `SAM-10001` oder `SAM-10004` fehlt die erwartete Spur ganz oder teilweise.
4. Nur eine sicher wiederholbare Aktion gezielt nachstellen. Ressourcen im Blick behalten, Uhrzeit und ersten abweichenden Schritt erfassen, Auszug sofort sichern. Kein erneuter Schreibzugriff auf Verdacht. Die Verfolgung beginnt erst mit der Aktivierung und kann CPU und Speicher stark beanspruchen.
5. Als Admin wieder `INFO` beziehungsweise den vereinbarten Ausgangswert speichern, einen vorübergehenden Startparameter zurücknehmen und die Rückkehr in den Betrieb wie in Schritt 2 prüfen. Stufe und „Aufrufverfolgung aus“ nachlesen. Bereits entstandene Diagnosezeilen bleiben bis zur regulären Bereinigung erhalten.

## Den Ausschnitt von oben nach unten lesen

Beispiel mit fiktiven Werten für das Zeilenformat. Der Ausschnitt zeigt den Beginn und das Ergebnis eines Gates.

```text
UTC-ms Versuch Revision Stufe Kennung Ergebnis Tiefe
1790000000010 0123456789abcdef unknown INFO G-11 START 0
1790000000020 0123456789abcdef unknown INFO G-11 FAILED 0
```

- **UTC-ms** ist der Zeitstempel in Millisekunden. Der Abstand zweier Zeilen ist kein gemessener Zeitaufwand eines Tests.
- **Versuch** besteht aus 16 kleinen Hexadezimalzeichen. Die lokale Kennung kann schon beim Wechsel von Planung zu Bewertung wechseln. Außerhalb eines Befehls kann sie zu einem Thread gehören. Sie ist keine Workflow-ID, Issue-Nummer oder Audit-Korrelation. Der Bericht allein beweist die Zuordnung zum Auftrag nicht.
- **Revision** bezeichnet den Programmstand des Dienstes. `+` steht für einen geänderten Arbeitsbaum, `?` für unklare Sauberkeit und `unknown` für fehlende Revisionsangaben. Den geprüften Projektcommit getrennt im Workflow lesen.
- **Stufe** bezeichnet die wirksame Protokollstufe. **Kennung** und **Ergebnis** immer zusammen lesen. **Tiefe** hilft, verschachtelte Aufrufe zu unterscheiden.
- Im Beispiel ist die erste sichtbare Abweichung `G-11 FAILED`. Öffne am Kandidaten die [Einzelkriterien](../assurance/acceptance.md). Der konkrete Auslöser, eine spätere Sperre und die Wirkung im SCM sind aus diesen zwei Zeilen allein unbekannt. Ein späteres `RETURN` besagt nur, dass der Aufruf regulär zurückkehrte.

**Bei einer Ausnahme** vom ersten betroffenen `UNWIND` zur aufrufenden Funktion zurückgehen. Weitere `UNWIND` können die Weitergabe derselben Ausnahme darstellen. Festhalten, welche erwartete Aktion fehlt, was danach noch bestätigt wurde und welche Folge offen ist. Ein fehlendes Ende kann durch Begrenzung, Pufferung oder Prozessende entstehen. `THROW` ist ein Generatorübergang. `YIELD` unterbricht, `RESUME` setzt fort. Keiner dieser Einträge bestätigt einen fachlichen Fehler für sich.

## Funktionskennung auflösen

`F-` gefolgt von 16 Hexadezimalzeichen kennzeichnet einen Python-Codeabschnitt. Die Kennung entsteht aus relativem Pfad, Anfangszeile, qualifiziertem Namen und gegebenenfalls Spalte. Eine Verschiebung kann sie ändern. In einer passenden installierten Python-Umgebung **mit identischem Quellstand und gleicher Python-Version** das Verzeichnis erzeugen und die exakte Kennung aus der Vorschau suchen.

```bash
python -m samuel.adapters.function_trace > funktionen.txt
```

Vergleiche Pfad, Zeile und Funktion mit der nächsten Aufrufebene. Bei unklarer Revision oder fehlendem Treffer keine Zuordnung raten. Die Verfolgung erfasst eigenen Python-Code im aktiven Interpreter. Ausgenommen sind der Recorder selbst, native Bibliotheken und andere Prozesse. Keine Funktionskennung ist ein allgemeiner Fehlercode.

## Umfang und Schutz

`GET /api/v1/dashboard/system-report` liefert nach Anmeldung den Dienststand. Das Recht `diagnostics:read` erlaubt die Versuchsliste und `?attempt=` mit der Kennung. Ohne dieses Recht wird die Versuchsanfrage mit HTTP 403 abgewiesen. Das API-Feld `details` zeigt den Umfang an. `partial`, `trace_failed`, `read_failed` und `write_failed` auf Einschränkungen prüfen. Die Antwort ist mit `Cache-Control: no-store` versehen.

Das lokale Verzeichnis `diagnostics` im Datenverzeichnis gehört dem Dienst. Fremdzugriff auf Ordner oder Dateien kann die Verarbeitung sperren. Keine Rechte pauschal erweitern. Ein Segment wechselt beim Schreiben nach zwölf Stunden oder vor Überschreiten von 50 MiB. Bei der Bereinigung entfallen Segmente ab sieben Tagen Alter, bei Platzdruck früher. Für den Bestand gilt ein Limit von 500 MiB. Beim Lesen ist der Ausschnitt auf 2 MiB begrenzt. Die Anzeige bietet bis zu 100 aktuelle Kennungen, je Auswahl höchstens 2.000 Zeilen, davon höchstens 1.800 Funktionszeilen. „Begrenzter Ausschnitt. Ältere oder beschädigte Einträge fehlen.“ und „Ausschnitt begrenzt oder unvollständig“ ernst nehmen. Auch „Ende des Ausschnitts“ bestätigt nur das Ende der Auswahl.

[Alle SAM- und Gate-Kennungen](../reference/diagnosecodes.md) · [Mein Auftrag steht](../workflows/stopp.md) · [Technische Referenz](../reference/quellen/readme-technical.md#lokaler-fehlerbericht) · [Störungen untersuchen](diagnostics.md)
