# Störungen anhand des betroffenen Schritts untersuchen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Störungen anhand des betroffenen Schritts untersuchen**
<!-- /Pfadanzeige -->

[Mein Auftrag steht](../workflows/stopp.md) · [Fehlerbericht und DEBUG](debug.md) · [SAM-, G- und F-Kennungen](../reference/diagnosecodes.md) · [Meldungen von A bis Z](../reference/meldungen.md) · [Technische Gründe](../reference/gruende.md)

Wenn ein Auftrag stehen bleibt, zuerst im Dashboard den letzten abgeschlossenen Schritt und den nächsten erwarteten Schritt lesen. Projekt, Issue, Versuch und Zeitpunkt festhalten. Ist eine [Planfreigabe oder fachliche Abnahme](../workflows/plan-approval.md) offen, kann die zuständige Person dort weitermachen. Meldet der Schritt einen technischen Fehler, beginnt die Untersuchung mit dem zugehörigen Befund.

## Passive Diagnose vor aktiven Proben

1. **Den gespeicherten Befund lesen.** In *Status* und *Einstellungen* stehen die zuletzt erfassten Voraussetzungen. Auf Zeitpunkt und ungeprüfte Bedingungen achten. Fehlt bei einer Modellroute eine Liveprobe, lässt sich daraus noch keine Aussage über die aktuelle Erreichbarkeit ableiten.
2. **Den Dienst prüfen.** Am Host führt `samuel health --json` den technischen Check aus. `samuel doctor` untersucht zusätzlich die vorgesehenen Bedingungen für Installation, Git-Anbindung und Konfiguration. Den Befund der Stelle zuordnen, an der der Auftrag wartet.
3. **Die betroffene Route gezielt testen.** Wenn der Modellaufruf scheitert, kann eine berechtigte Person unter **Diagnose → Modellzugänge live prüfen** eine aktive Anbieterprobe auslösen. Gelingt sie, ist der Zugang für diese Probe erreichbar. Ob der Auftrag starten darf, hängt weiterhin von Projektbindung, Freigabe und den übrigen Voraussetzungen ab.

<a id="vom-symptom-zur-handlung"></a>

## Betriebsstart und Ereigniszustellung

| Beobachtung | Nächste Prüfung |
| --- | --- |
| Dashboard erreichbar, kein Auftrag läuft | Betriebsmodus, registrierte Projektbindung und ausdrücklichen Betriebsstart prüfen. Im Watch-Pfad Startlabel, Risikogrenze und belegten Platz kontrollieren. |
| Ereignis erreicht einen Empfänger nicht | Unter Settings die Fehlerwarteschlange ansehen. Einträge und Empfänger prüfen. Eine ausgewählte erneute Zustellung kann die Produktaktion auslösen; ein Audit-Replay untersucht dagegen frühere Ereignisse. |

## Häufige Blockaden auflösen

### Die Planfreigabe kommt beim Worker nicht an

In *Workflow* Planfassung und Freigabeentscheidung lesen. Bei abgelehnter Zustellung Akteur und Freigabeweg für den aktuellen Plankommentar prüfen. Nur eine noch offene Freigabe über den [vorgesehenen SCM-Weg](../workflows/plan-approval.md) erteilen.

**Erfolgskontrolle.** Die Entscheidung ist für genau diesen Plan angenommen. Der nächste Schritt oder ein eigener Blockiergrund wird sichtbar.

### Gate 11 sperrt trotz grüner Tests

Am Kandidaten Vertrag, Head und die betroffene Kriterien-ID vergleichen. Bei `manual_pending` die im Issue ausgegebene gebundene Abnahme fachlich prüfen. Bei `missing_evidence` die fehlende Bindung bestimmen. Bei `skipped_precondition` zuerst das vorangegangene Pflichtgate untersuchen.

**Erfolgskontrolle.** Nach der vorgesehenen Abnahme oder erneuten Prüfung sind die Pflichtkriterien für denselben Vertrag und Head bestanden.

### Die Modellroute scheitert

Die wirksame Aufgabenroute einschließlich Zeitfenster mit dem fehlgeschlagenen Aufruf vergleichen. Als Operator **Diagnose → Modellzugänge live prüfen** wählen. Die Anzeige nennt alle fünf Aufgaben. Lies bei der betroffenen Aufgabe Anbieter und Ergebnis. Je nach Befund Endpunkt, Zugang oder Modell-ID korrigieren und die Änderung übernehmen. Bei einem Budgetstopp das [Auftragsbudget](configuration.md) getrennt prüfen.

**Erfolgskontrolle.** Die Routenprobe gelingt. Beim nächsten zulässigen Aufruf Modellkennung, Antwort und Verbrauch für die Aufgabe kontrollieren.

### Branchschutz und externer CI-Runner

Bei **Branch-Protection (Release)** mit HTTP 403 als Dashboard-Admin **Diagnose → Branchschutz prüfen** öffnen. Kontrolliere Server und Repository im Dialog. Gib einen temporären SCM-Zugang ein, der die Schutzregel dieses Repositorys lesen darf, und wähle **Jetzt prüfen**. Bei einer gültigen Regel verschwindet der Fehler. Die nächste normale Projektprüfung verwendet wieder den Runtime-Bot. Fehlt ihm das Leserecht, nennt der Hinweis für eine Stunde den letzten bestandenen separaten Check. Eine tatsächlich fehlende Schutzregel muss ein Berechtigter im SCM einrichten und danach erneut prüfen.

Bei **CI-Runner für Pull Requests** in Gitea erst **Runner im Zielrepository ansehen**, dann **Einstellungen im Zielrepository öffnen** wählen. Der zweite Klick öffnet Gitea. Melde dich dort mit einem für diese Repository-Einstellungen berechtigten SCM-Konto an. Vergleiche das geforderte `runs-on`-Label mit der Runnerzeile und dem Online-Status. `Idle` bzw. `Leerlauf` bedeutet, dass der registrierte Runner gerade keinen Job bearbeitet. Ein bereits bestandener PR-Job und ein eingeschränkter Zugriff des Bots auf die Runnerliste können gleichzeitig angezeigt werden. Das Dashboard-Konto und das Konto in Gitea haben getrennte Rechte.

### Fehlende Workflow-Labels ergänzen

Wähle beim Labelbefund als Admin **Workflow-Labels prüfen**. Der Fokus springt in **Einrichtung → 1. Repository und Arbeitskopie** auf **Repository prüfen**. Das Ergebnis am Button nennt die fehlenden Labels. Aktiviere **Fehlende Workflow-Labels im gewählten Repository anlegen** und speichere die Einrichtung. Bei der Ersteinrichtung heißt der Button **Prüfen und starten**, nach dem Start des verwalteten Dienstes **Prüfen und speichern**. Meldet das Speichern fehlendes Schreibrecht, prüfe das Repository-Konto und dessen Berechtigung im Zielrepository. Erneut speichern und unter **Diagnose → Projekt erneut prüfen** kontrollieren, dass der Labelbefund verschwunden ist.

### Docker-Arbeitskopie nach einem Hostwechsel prüfen

Zeigt **Diagnose** einen Fehler bei **Project binding (local source)**, auf dem Dockerhost `samuel doctor` aufrufen. Ist der Name bereits belegt, verwende anstelle von `samuel` den vom Installer genannten Pfad. Bei `project_source_identity_changed` unterscheidet sich die Identität des eingebundenen Verzeichnisses von der registrierten Quelle. Prüfe, ob das ursprüngliche Volume mit der registrierten Arbeitskopie am vorgesehenen Hostpfad eingehängt ist. Ein identischer Verzeichnisname allein reicht nicht aus. **Projektbindung prüfen** zeigt den erforderlichen Eingriff am Host direkt bei der Diagnose. Die Prüfung nach Wiederherstellung der ursprünglichen Quelle wiederholen. Für einen anderen Checkout ist eine neue Installationsbindung erforderlich. Den ursprünglichen Bestand erhalten. [OCI-Projektbindung](../getting-started/setup.md)

### Push oder PR nach einem Abbruch klären

Remote-Head und offenen PR im SCM lesen. Mit `samuel resume list --json` und `samuel resume inspect CHECKPOINT_KEY --json` den gespeicherten Schritt vergleichen. Nur einen als fortsetzbar ausgewiesenen [Checkpoint fortsetzen](../workflows/recovery.md#resume).

**Erfolgskontrolle.** Im SCM den erwarteten Commit und PR erneut lesen und dem Versuch zuordnen. Bei widersprüchlichem Stand die Befunde sichern und den Abgleich klären.

## Ein erforderlicher CI-Check bleibt offen

1. Im Pull Request den Namen des erforderlichen Checks und den aktuellen Head feststellen. In Gitea Actions den zugehörigen Workflow, Lauf und Versuch öffnen. Ein positives Ergebnis für einen früheren Commit beantwortet die Frage zum aktuellen Stand nicht.
2. Ist der Job noch nicht gestartet, das angeforderte Runner-Label mit dem bereitgestellten Runner vergleichen. Bei einem ausgeführten Job den Workflow-Commit, das Container-Image und die verwendeten Actions feststellen. Die [CI-Referenz erklärt die Zuordnung zum Commit](quellen/ci-runner-operations.md#freigegebener-vertrag).
3. Den resultierenden Pflichtstatus erneut im SCM für denselben Head prüfen. Ein erfolgreicher Repositoryjob belegt dessen Ergebnis. Für einen ausdrücklich beauftragten externen Prüfer gelten zusätzliche Bindungen an Auftrag, Werkzeug und Umgebung. [Externe Prüfergebnisse einordnen](../overview/external-evidence.md)

Bleibt der CI-Job bereits vor der Ausführung in der Warteschlange, kann das für den internen Runner zuständige Team [Jobannahme und laufende Jobs prüfen](../projektentwicklung/testumgebung.md#nimmt-der-runner-neue-jobs-an).

## Wenn der Worker keinen neuen Arbeitsbereich anlegen kann

Die Kapazitätsprüfung läuft vor der ersten Änderung am Kandidaten. Mit `samuel workspace list --json` die vorhandenen Einträge lesen, einen auffälligen Eintrag mit `samuel workspace inspect WORKSPACE_ID --json` untersuchen. Der Fehlercode entscheidet, wo weiterzusuchen ist.

| Beobachtung | Was prüfen? | Erfolgskontrolle |
| --- | --- | --- |
| `workspace_capacity_insufficient` | Auf dem Dateisystem von `workspace.work_dir` den freien Platz prüfen. Von ihm zieht der Manager Reserven aktiver bzw. entstehender Arbeitsbereiche und die Reserve für den neuen Versuch ab. Erst dann vergleicht er mit dem Mindestrest. | Nach Bereitstellung von Platz oder geordnetem Abschluss belegender Versuche bleibt der Mindestrest gewahrt. |
| `workspace_quarantine_capacity` | Anzahl und reservierten Speicher der Einträge in Quarantäne untersuchen. Ein neuer Versuch wird blockiert, wenn die Anzahlgrenze erreicht ist oder Quarantänereserven plus neue Reserve das Budget überschreiten. | Nach Prüfung und geordneter Bereinigung liegt die Belegung wieder innerhalb beider Grenzen. Die zugehörigen Nachweise vor dem Verwerfen prüfen. |

Die Vorgaben in `config/agent.json` sind `workspace.reserve_mebibytes` = 128 MiB je Arbeitsbereich, `workspace.minimum_free_mebibytes` = 512 MiB Mindestrest, `workspace.quarantine_max_count` = 8 Einträge und `workspace.quarantine_max_mebibytes` = 2048 MiB. `workspace.quarantine_retention_hours` = 168 Stunden bestimmt die bei der Quarantäne eingetragene Frist. Ihr Ablauf allein belegt keine Freigabe des belegten Speichers. [Zustand sichern und abgleichen](restore.md)

## Zustand und Arbeitsbereiche sichern

`samuel state status --read-only --json` und `samuel workspace list --json` lesen getrennte Bestände. Mit `samuel workspace inspect WORKSPACE_ID --json` Herkunft und Status des betroffenen Arbeitsbereichs prüfen. Vor Quarantäne, begründetem Verwerfen oder Bereinigung die vorhandene Evidence und Aufbewahrungsgrenzen prüfen. Beschränkte Dashboardlogs durch den originalen Auditpfad und die Quellen im SCM ergänzen. [CLI-Referenz](../reference/cli.md) · [Betriebsdiagnose](quellen/dashboard.md)

Bei einem Verlust des Laufzeitstands [Sicherung, Restore und Abgleich durchführen](restore.md).

## Lokale Budgetprüfung blockiert einen Modellaufruf

Im Audit steht `LLMBudgetBlocked`. Im Issue und im Dashboard steht der Grund des Versuchs, zum Beispiel `workflow_budget:state_locked`. Die Meldung betrifft das Budget dieses Workflows. Bei `state_locked` war die lokale Zustandsdatenbank belegt. Prüfen Sie gleichzeitig laufende Schreibvorgänge und warten Sie deren Abschluss ab. Bei `workflow_token_budget_exhausted` prüfen Sie Verbrauch, offene Reservierungen und das freigegebene Tokenlimit.

Der Fehler kann beim Reservieren vor dem Modellaufruf oder beim Verbuchen danach auftreten. Das Audit des Versuchs zeigt die jeweilige Phase. Nach Klärung verwenden Sie die angebotene Wiederanlaufaktion am Issue. Ein neuer Plan erfordert wieder Ihre Freigabe.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#störungen-anhand-des-betroffenen-schritts-untersuchen) |
