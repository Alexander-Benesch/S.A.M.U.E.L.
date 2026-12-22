# Vom leeren Dockerhost bis zum geprüften Merge

[Handbuch](../index.md) → [Erste Schritte](index.md) → Praxisleitfaden

**Was du am Ende belegen kannst.** Eine Person öffnet den Auftrag im SCM, prüft die Freigabe und erkennt am Zielbranch, ob genau die vereinbarte Änderung angekommen ist. Der Leitfaden beschreibt die Alpha v2.0.0a61. Das durchgängige Beispiel ist eine Übungsaufgabe. Der [frühere echte Ranglistenlauf](first-run.md) zeigt historische Nachweise für eine andere Version.

## 1. Den Ausgangsstand vorbereiten

Verwende einen frischen Linux/amd64-Testhost und ein Testrepository mit geschütztem Zielbranch, funktionierender Projekt-CI und bekanntem Ausgangscommit. Die Alpha ist für Neuinstallationen vorgesehen. Für ein bestehendes System zuerst [Sicherung und Wiederherstellung](../operations/restore.md) klären. Die nachfolgenden Schritte sind kein In-place-Update.

**Übungsauftrag.** In einer bestehenden Webseite soll eine Schaltfläche „Standard“ den ursprünglichen Hintergrund wiederherstellen. Vorher Verhalten, Dateipfade und bereits vorhandene Schaltflächen prüfen. Einen bekannten Projekt-Test vorab am Ausgangsstand kontrollieren. Für den Vergleich später dieselbe Browseransicht und denselben Test verwenden. Bei abweichendem Projekt zuerst eine dort überprüfbare Aufgabe wählen.

## 2. Installieren und anmelden

1. Als Betreiber Docker Engine ab 26, Compose ab 2.26, `curl`, `sudo`, interaktives Terminal und Erreichbarkeit von GitHub und GHCR prüfen. In der Standardkonfiguration für den ersten Workspace mindestens 640 MiB frei halten. Weitere Reservierungen kommen hinzu.
2. Den Installer wie in der [Anleitung](install.md) in ein leeres Verzeichnis laden. Vor dem Start die Prüfsumme mit den [Release Notes](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61) vergleichen. Bei Prüffehler abbrechen. Die Ausgabe für den Zugang und den tatsächlich verwendeten Port lesen. Standard ist lokaler Zugriff. Für einen entfernten Rechner einen SSH-Tunnel zum angegebenen Port oder einen eingerichteten HTTPS-Reverse-Proxy benutzen. Direktes HTTP im Netzwerk erfordert ausdrückliche Bestätigung und überträgt Zugangsdaten unverschlüsselt.
3. Das erste Admin-Konto einrichten. Ein zweites Konto ist optional. Erst bei „Der Betriebsstart läuft im Hintergrund. Du kannst dieses Terminal schließen.“ darf das Installer-Terminal geschlossen werden. Einen benötigten SSH-Tunnel offenlassen.
4. Über die angezeigte Adresse anmelden. Der sichtbare Einrichtungsdialog belegt die Erreichbarkeit. Die Projektprüfung und der Betriebsstart folgen noch.

## 3. Projekt und Modelle anbinden

Als Administrator **Einrichtung → 1. Repository und Arbeitskopie** öffnen. SCM, Basisadresse, `owner/name`, Botzugang und gebundene Arbeitskopie abgleichen. **Repository prüfen** verwenden. Fehlende Labels nur im richtigen Repository mit dem erforderlichen Schreibrecht anlegen. Getrennt nachweisen, dass der Zielbranch geschützt ist und der erwartete CI-Job für neue PRs tatsächlich läuft. Ein Leserecht für das Repository genügt dafür nicht.

Unter **2. Modellanbieter verbinden** jeden benötigten Zugang einzeln prüfen und speichern. Die Zuordnung für Planung, Umsetzung, Review, Healing und Evaluation prüfen. Bei **Manuell** gilt der [Weg über die Dateibrücke ohne Modell-ID](../overview/llm-routing.md#die-dateibrücke-im-betrieb-prüfen). Unter **3. Weitere Konten (optional)** bei Bedarf ein Operator-Konto anlegen. [Einrichtung, Projektbindung und Start](setup.md) erklärt die Werte.

**Vor dem ersten Auftrag** den Rückweg festlegen. Der Einzelstart mit `samuel run` überwacht spätere Freigaben nicht. Für die Freigabe per Label muss Watch das Projekt scannen oder ein eingerichteter Webhook das Labelereignis zustellen. `samuel watch --once` durchsucht das gesamte konfigurierte Repository und kann weitere fällige Aufträge auslösen. Der Labelweg und der signierte SCM-Webhook haben unterschiedliche Voraussetzungen. Für Freigabekommentare muss der konfigurierte Webhook das Ereignis liefern. Für die Rückmeldung eines externen Merges den Webhook prüfen. Bei Gitea ist auch die optionale Aktivitätsabfrage möglich. Der GitHub-Adapter unterstützt diese Abfrage nicht. Die Beobachtung neuer Ready-Labels allein bestätigt keine Merge-Rückmeldung.

## 4. Den Prüfweg vor der Freigabe testen

Unter **Weitere Projekteinstellungen → Prüfweg für das Projekt** feststellen, welche Nachweise der Dienst tatsächlich ausführen darf. Ein installiertes Testwerkzeug, die Abhängigkeiten des Projekts und die CI im Zielrepository sind drei getrennte Voraussetzungen. Bei lokalem pytest den [Einrichtungsweg für pytest](../operations/pytest-toolchain.md) prüfen. Bei externen Prüfungen die [Bindung an Auftrag und Stand](../overview/external-evidence.md) kontrollieren.

Als Admin **Prüfen und starten** wählen. Auf die Abschlussmeldung im Dashboard warten. Unter **Status → Befehle auf dem Host** siehst du `samuel doctor`. Führe diesen Befehl auf dem Dockerhost aus. Ist der Name bereits belegt, verwende anstelle von `samuel` den vom Installer genannten Pfad. Unter **Diagnose** Fehler einzeln korrigieren und die Projektprüfung wiederholen. Erst bei betriebsbereitem Projekt fortfahren. Nach einer Abmeldung mit der vorgesehenen Alltagsrolle den Zugriff kontrollieren.

**Gegenprobe im getrennten Testprojekt.** Ein Auftrag benötigt zwingend einen bestimmten Test, der lokale Prüfweg ist gesperrt und kein qualifizierter externer Einzelnachweis steht bereit. Die Planung soll die fehlende Voraussetzung vor der Freigabe melden. Bei `plan_verification_method_unavailable` den [Prüfweg klären](../workflows/stopp.md#start). Die Anforderung bleibt bestehen.

## 5. Ein Issue starten

Beschreibe Ausgangsverhalten, gewünschte Änderung, erlaubte Dateien und beobachtbaren Erfolg. Beispiel für den Text im Issue:

> Nach dem Wechsel der Hintergrundfarbe stellt ein Klick auf „Standard“ den bisherigen Verlauf wieder her. Die vier vorhandenen Farben bleiben bedienbar. Ändere nur die dafür erforderlichen, im Projekt vorhandenen Dateien. Prüfe den Wechsel und das Zurücksetzen am selben Stand.

Ergänze die zuvor festgestellten Pfade und den konkreten Test des Projekts. Nenne bereits vorhandene Funktionen ausdrücklich. Ein Dateiname in einer Prüfung bedeutet keine pauschale Erlaubnis zur Änderung.

**Genau einen Startweg wählen.** Für automatische Verarbeitung schaltet der Admin unter **Status → Automatische Verarbeitung** die Beobachtung ein. Am offenen Issue `ready-for-agent` setzen. Alternativ einen [Einzelstart](../workflows/run.md) im Profil `standard` verwenden. Im Dashboard die Übernahme für das richtige Projekt und Issue prüfen. Das Profil bestimmt, welche Schritte automatisch folgen. [Profilvergleich](../overview/profiles.md)

## 6. Die Planfassung verantworten

Im Plankommentar tatsächliche Fundstellen und verknüpfte Stylesheets lesen. Eine Verzeichnisangabe, eine automatisch gefundene Stelle oder ein Prüfhinweis erweitert den erlaubten Umfang nicht. Der Plan muss erklären, wie das Verhalten entsteht. Wenn die Klicklogik in einer weiteren Datei liegt, deren Bearbeitung ungeklärt ist, vor Freigabe klären. Die technische Punktzahl allein bestätigt die Umsetzbarkeit nicht.

Bei einem menschlichen Freigabeschritt `status:plan` abwarten, dann `status:approved` setzen. Alternativ den eingerichteten Kommentarweg verwenden. Die berechtigte Person prüft unter **Workflow → Issue-Detail → Menschliche Planfreigabe**, dass diese Planfassung angenommen wurde. Bei fehlender Bestätigung [Freigabe prüfen](../workflows/stopp.md#freigabe).

## 7. Kandidat und Nachweise vergleichen

1. Im SCM den konkreten Commit des Arbeitsbranches mit der Basis vergleichen. Sind alle geänderten Dateien vereinbart? Liegt eine Änderung außerhalb des Auftrags, anhalten und klären.
2. Unter **Workflow** für denselben Head die [Pflichtgates](../assurance/gates.md) und [Akzeptanzkriterien](../assurance/acceptance.md) lesen. Für den Test kontrollieren, dass der richtige Selektor tatsächlich lief. Ein Textfund beweist keinen Klick. Bei Fehler und offener Sichtprüfung zusammen [Gate 11 klären](../workflows/stopp.md#gate11).
3. Steht nur die menschliche Abnahme aus, den Kandidaten in der vorgesehenen Testumgebung öffnen. Erst die Farbe wechseln, dann „Standard“ wählen und mit der Ausgangsansicht vergleichen. Auch jede zuvor funktionierende Farbe prüfen. Bei negativem Ergebnis keine Bestätigung erteilen.
4. Nur nach erfolgreicher Prüfung den für dieses Kriterium angebotenen [vollständigen Abnahmekommentar](../workflows/plan-approval.md) unverändert am vorgesehenen Ort verwenden. Kriterium, Vertrag und Commit müssen übereinstimmen. Das nachgelesene Ergebnis muss diese Bindung zeigen.

## 8. Review, CI und Merge getrennt kontrollieren

Im Standardprofil folgt das Produktreview auf die PR-Anlage. Neue und geänderte Tests darauf prüfen, ob sie am geforderten Objekt überhaupt scheitern können, wenn das Verhalten fehlt. Kontrolliere Entscheidung, Begründung und geprüften Stand. **Review abgeschlossen** kann ein blockierendes Urteil enthalten. Bei Änderungen am Head die Nachweise erneut abgleichen.

Den Pflichtjob des Zielprojekts für den aktuellen PR-Head, die Berechtigungen und den Branchschutz prüfen. Die berechtigte Person beziehungsweise der ausdrücklich konfigurierte und zulässige Mergeweg übernimmt den PR erst bei erfüllten Bedingungen. [Review und Übernahme](../workflows/review.md)

## 9. Am Zielstand abschließen

Im SCM gemergten PR und Zielbranch zurücklesen. Ein Merge bestätigt die Übernahme in den Zielbranch. Ob die Änderung in der laufenden Anwendung sichtbar ist, hängt von der Bereitstellung im Projekt ab. Den tatsächlich betriebenen Stand getrennt kontrollieren. Merge-Commit und ursprünglicher Kandidaten-Head können verschiedene Kennungen haben. Den Bezug über den PR nachweisen. Die Funktion auf dem tatsächlich übernommenen Stand erneut prüfen. Erst dann Issuezustand, Kommentar, Labels und letzten Workflowversuch getrennt kontrollieren. Bleibt `status:wip` bestehen, [Rückmeldung untersuchen](../workflows/stopp.md#rueckmeldung).

Für die Übergabe Projekt, Issue, Plan, Vertrag, geprüften Head, PR, Pflichtjob, Urteil, Zielstand und sichtbares Ergebnis festhalten. Bei einem Abbruch die erste Abweichung und bereits eingetretene Wirkungen ergänzen. [Fehlerbericht sichern](../operations/debug.md) · [Meldungen finden](../reference/meldungen.md) · [Wiederanlauf](../workflows/recovery.md)
