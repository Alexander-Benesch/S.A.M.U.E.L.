# Modulverzeichnis des Produktpakets

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [Integrieren und entwickeln](../index.md) → **Modulverzeichnis des Produktpakets**
<!-- /Pfadanzeige -->

Wer einen Anschluss oder Handler ändert, kann hier von der Aufgabe zur zuständigen Datei wechseln. Jede Datei unter `samuel/` ist ihrem Fachbereich zugeordnet. Testdateien nennen konkrete Prüffälle und den lokalen Aufruf. Konfiguration, Schemas und Promptdateien sind als Daten gekennzeichnet.

| Bereich | Zuständigkeit |
| --- | --- |
| [Prozessstart, CLI und Release](einstieg.md) | Die CLI wählt Projekt und Modus, der Server stellt die HTTP-Oberfläche bereit. |
| [Core, Nachrichtenbus und Verdrahtung](kern.md) | Commands fordern eine Handlung an. |
| [Core-Verträge, Daten und Prüfungen](vertraege.md) | Plan, Prüfkandidat, Kriterien, Review und Beobachtung besitzen unterschiedliche Bindungen. |
| [Core-Konfiguration, Zustand und Wiederaufnahme](laufzeit.md) | Konfiguration und Laufzeitstatus besitzen getrennte Zuständigkeiten. |
| [Auftragsauswahl, Planung und Implementierung](planung.md) | Watch wählt geeignete Issues aus. |
| [Prüflauf, Review und Heilung](pruefung.md) | Die PR-Prüfung erhält den Kandidaten und das Profil. |
| [Audit, Auswertung und Projektionen](beobachtung.md) | Ereignisse lassen sich aufzeichnen, klassifizieren und auswerten. |
| [Dashboard, Einrichtung und Betriebsdienste](bedienung.md) | Diese Fachkomponenten bedienen Einrichtung, Projektstatus, Diagnose und weitere Betriebsaufgaben. |
| [Modellanbieter und Antwortformate](modell.md) | Anbieteradapter setzen den gemeinsamen Port in das jeweilige Übertragungsformat um. |
| [Modellrouting, Prompts, Verbrauch und Kosten](routing.md) | Für einen Aufruf bestimmen Aufgabe und Zeitfenster die Route. |
| [Git, SCM und externe Prüfläufe](scm.md) | Git-Transport, Plattform-API, Revisionsvergleich und externe Prüfnachweise haben unterschiedliche Eingänge. |
| [Webzugriff, Audit und Ereignisausgabe](adapter.md) | HTTP-Adapter vermitteln Anfragen an den Fachpfad. |
| [Codeanalyse, Arbeitsbereiche und Speicherung](werkzeuge.md) | Skeleton-Builder ermitteln Symbolbereiche. |
| [Öffentliche Erweiterungen und Dokumentinventar](extern.md) | Die externe Vertragsgrenze verarbeitet versionierte Daten. |

## Eine Schnittstelle lesen

Unter jedem Modul stehen sein Zweck und, soweit vorhanden, Beispiele für statisch erkennbare Aufrufe anderer Produktmodule. In den aufklappbaren Signaturen stehen Parameter in Aufrufreihenfolge und der deklarierte Rückgabetyp hinter dem Pfeil. Ein Stern trennt reine Schlüsselwortparameter. Ein ausgelassener Standardwert oder ein zusammengesetzter Argumentausdruck ist mit `…` gekennzeichnet. Fehlt eine Rückgabeannotation, bleibt der Typ offen. Die Signaturen umfassen Funktionen, Methoden und Eigenschaften der Implementierung einschließlich interner Hilfen. Bei einer Eigenschaft genügt der Zugriff über den Attributnamen. Über die Verwendung eines zur Laufzeit injizierten Adapters entscheiden Bootstrap und Konfiguration.

## Zwei Wege durch den Code

- **Nachtmodell auswählen.** Der [Zeitrouter](routing.md#samueladaptersllmscheduled_routingpy) erhält Nachrichten und den Schlüssel `task`. Mit der Zeitregel für diese Aufgabe prüft er das aktive Fenster. Er übergibt dieselben Nachrichten, `task` und die weiteren Aufrufoptionen an den gewählten Adapter und liefert dessen `LLMResponse` zurück. [Betrieb der Modellrouten](../../operations/modellbetrieb.md)
- **Einen Kandidaten prüfen.** Der [PR-Handler](pruefung.md#samuelslicespr_gateshandlerpy) verbindet Issue, Branch, Diff und Planbindung zum Prüfkontext. Ein zusätzlicher Adapter erhält diesen Kontext mit `run(context)` und liefert Kennung, Ergebnis und Grund als `GateResult`. Der Handler wertet die Ergebnisse im aktiven Profil aus. [Prüfadapter implementieren](../extensions.md#einen-prüfadapter-ergänzen)

Quellstand des Produktpakets: `7308fce1`. Der Katalog erfasst 360 Python-Dateien und 18 zugehörige Datendateien bzw. Paketressourcen.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](../index.md) | [Nach oben](#modulverzeichnis-des-produktpakets) |
