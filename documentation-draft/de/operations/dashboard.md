# Dashboard, Identitäten und Berechtigungen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Dashboard, Identitäten und Berechtigungen**
<!-- /Pfadanzeige -->

[Fehlerbericht und DEBUG](debug.md) · [Meldungen von A bis Z](../reference/meldungen.md)

Bei lokaler Anmeldung bestimmt die Rolle, welche Ansichten und Aktionen verfügbar sind. Für eine Untersuchung zuerst die lesende Ansicht wählen, für eine aktive Probe die dafür vorgesehene Berechtigung.


### Dashboard-Konten ab a43

Beim Anlegen eines Kontos wählst du **Admin** oder **Operator**. Der Admin verwaltet die Einrichtung und kann den Betriebsstatus lesen. Der Operator kann die Betriebsansichten lesen, den Modellkatalog aktualisieren und im Leerlauf das Modellrouting bearbeiten. Für Operatoränderungen sind die bereits gebundenen Anbieter des Standard-/Fallback-Routings bzw. der bestehenden Aufgabenroute maßgeblich. Besondere Endpunkt- oder Promptvorgaben bleiben in der Adminverwaltung. Bestehende Spezialrollen behalten ihre Zuordnung.

Bei einer bestehenden lokalen Sitzung bleibt **Abmelden** nach dem Neuladen auch im Tab **Diagnose** erreichbar. Für den Kontowechsel **Abmelden** wählen und die Zugangsdaten des anderen Dashboard-Kontos eingeben.

Für einzelne Modellrouten verwendest du **Settings → LLM Task Configuration → edit**. Für einen ausdrücklich geöffneten Konfigurationsentwurf zeigt **Settings → Operator-Konfiguration** den Bearbeitungsstand. Übernehmen oder Verwerfen beendet die Bearbeitung. Ein Kontowechsel ändert den Betriebsmodus nicht. Bei aktiver Arbeit greift weiterhin die bestehende Leerlaufprüfung.

## Wer darf welchen Schritt ausführen?

| Aufgabe bei lokaler Anmeldung | Benötigte Rolle oder Bedingung |
| --- | --- |
| Nur Dienststand des Fehlerberichts speichern | Angemeldete Person, auch Viewer |
| Versuch im Fehlerbericht lesen | Auditor, Operator oder Administrator mit `diagnostics:read` |
| Wiederanlauf lesen | Auditor, Operator oder Administrator |
| Angebotenes weiteres Vorgehen im Workflow auslösen | Operator oder Administrator mit `RUN_OPERATIONS`, interaktiver Sitzung und CSRF-Schutz. Die erlaubte Aktion hängt zusätzlich vom Versuch ab. |
| Automatische Watch-Verarbeitung umschalten | Administrator im gestarteten Betriebsdashboard |
| Aufgabenroute über den Operator-Weg bearbeiten | Sitzung mit Rolle `operator` und passendem Konfigurationsstand. Für diesen Weg prüft der Dienst die konkrete Rolle. |
| Einrichtung und Systemeinstellungen ändern | Administrator, erforderlicher Betriebsmodus und zulässiger Übergang |

Eine Dashboard-Rolle allein erteilt keine SCM-Rechte. Die [HTTP-Referenz](../reference/api.md) unterscheidet Berechtigung und zusätzliche Bedingungen am Endpunkt.

## Die passende Ansicht öffnen

**Hell oder Dunkel** oben rechts wechselt das Farbschema. Der Browser merkt sich die Auswahl. In beiden Ansichten sind Aktionen blau. Ein abgeblendetes Feld oder eine abgeblendete Schaltfläche ist gesperrt. Grün kennzeichnet eine erfolgreiche Prüfung, Rot einen Fehler. Gelb weist auf eine Warnung oder einen offenen Schritt hin. Lies den Text neben dem Ergebnis. Ein erfolgreicher Einzelschritt kann zu einem noch laufenden Auftrag gehören. Auf schmalen Bildschirmen lassen sich breite Tabellen innerhalb ihres Abschnitts seitlich verschieben.

Für einen konkreten Auftrag beginnt die Suche bei **Workflow**, mit der Issue-Nummer und dem betreffenden Versuch. Von dort ergibt sich die nächste Ansicht. Ist eine Freigabe fraglich, hilft der Vergleich mit dem Ereignis im Issue. Geht es um einen Modellaufruf, liefert **LLM & Kosten** die erfassten Verbrauchsdaten. Bei einem Problem mit der ganzen Installation sind **Status** und **Self-Check** der bessere Einstieg.

| Ansicht | Aufgabe und Ergebnis |
| --- | --- |
| Status | Version, Betriebsmodus und beobachtete Gesundheit lesen. Bereitschaft und Qualifikation getrennt prüfen. |
| Workflow | Issue und Versuch wählen. Stages, freigegebenen Plan, Gate- und Kriterienergebnisse sowie den PR-Link aufrufen. |
| Activity | SCM-Aktivitäten nach Mensch oder Bot filtern. Zeitpunkt und Akteur mit dem betreffenden Issue vergleichen. |
| Probleme | Bei Stillstand nach Issue, Schweregrad und Kategorie filtern. Den beschriebenen nächsten Prüfweg und die zugehörigen Ereignisse öffnen. |
| Fehlerbericht | Prüfe die wirksame Stufe. Wähle mit Diagnoserecht einen Versuch und speichere die Vorschau lokal. Ergänze deine Beschreibung beim Anhängen. |
| Logs | Kategorie, Text oder Level eingrenzen und Metadaten aufklappen. Die Ansicht enthält einen begrenzten Ausschnitt der Auditdaten. |
| LLM & Kosten | Aufrufe, Modellkennung, Verbrauch und Kostenschätzungen zum betrachteten Zeitraum prüfen. |
| LLM Quality | Beobachtete Serien je Aufgabe, Anbieter und Modell lesen. Unzugeordnete Aufrufe und fehlende Daten bleiben erkennbar. |
| Security | Integritätsereignisse, Schutzregeln, Branchschutz und OWASP-Kategorien untersuchen. Kategorie und bestätigter Befund haben unterschiedliche Aussagekraft. |
| Compliance | Attribution, konfigurierte Risikoklasse und Frameworklegenden für die jeweilige Fassung lesen. |
| Einrichtung | SCM, Modelle und Projekt im Setup erfassen, separat testen und ausdrücklich speichern. |
| Settings | Gespeicherte und wirksame Konfiguration, Aufgabenrouten, Rollen, Labels, Fehlerzustellungen und Updatevorbereitung prüfen. |
| Self-Check | Aktive Prüfungen mit passenden Rechten auslösen und für jede geprüfte Route Ergebnis und Zeitpunkt lesen. |

### Warum ist ein Feld gesperrt?

- **Documentation Extension und Feature Flags** lassen sich als Administrator im Setup ändern. Im verwalteten Betrieb oben **Admin-Einstellungen bearbeiten** wählen. Änderungen speichern und den Betrieb wieder starten. Öffne Settings erneut und vergleiche den gespeicherten mit dem wirksamen Wert.
- **LLM Default & Fallback und LLM Task Configuration** erlauben einem Operator im Betrieb die Zuordnung bereits eingerichteter Anbieter. Bei einer aufgabenspezifischen Serveradresse bleiben die Standardanbieter und der Anbieter sowie der Zeitplan dieser Aufgabe für den Operator gesperrt. Das Modell der Aufgabe bleibt bearbeitbar. Bei zusätzlichen Zeitplanfeldern muss ein Administrator den Zeitplan ändern.
- **Hostwartung** sperrt das Operator-Routing bis zum Betriebsstart. Während der Einrichtung kann ein Administrator den Prompt im Konfigurationsentwurf bearbeiten. Ein fremder Entwurf kann nur vom zugehörigen Konto geprüft, übernommen oder verworfen werden. Die gesonderte Wiederherstellung durch einen Administrator verwirft den Entwurf. Vorher mit der bearbeitenden Person abstimmen.
- **Laufende oder fortsetzbare Aufträge** können den Wechsel oder das Speichern verhindern. Unter **Workflow** den betroffenen Versuch prüfen. Nach dem Abschluss den Status neu laden und die Änderung wiederholen. Die Meldung beim Speichern gibt Auskunft darüber, ob der Dienst die Änderung angenommen hat.

### Diagnosebefunde richtig lesen

Die Workflowansicht unterscheidet den Zustand des Versuchs, das SCM-Label und den tatsächlichen Merge. Unter **Probleme** lassen sich wiederholte Meldungen zu einem Issue gemeinsam untersuchen. Die Ansicht **Logs** zeigt höchstens 200 Einträge und bevorzugt ungelöste Hinweise zur Planfreigabe. Für die Beurteilung einer Übernahme den [Nachweis am konkreten Commit prüfen](../assurance/evidence.md).

Nach der Einrichtung zeigt **Status → Befehle auf dem Host** die Aufrufe für Hilfe, Projektprüfung und Einzelstart. Auf dem Dockerhost genügt normalerweise `samuel --help` aus jedem Verzeichnis. Für Betriebsbefehle nutzt der Starter die vorhandene sudo-Berechtigung des Linux-Kontos. Ist der Name bereits belegt, nennt der Installer den verfügbaren Pfad. Nativ die installierte CLI im Suchpfad verwenden oder den ausgegebenen CLI-Pfad aufrufen.

Unter **Status → Automatische Verarbeitung** kann der Admin die Verarbeitung von `ready-for-agent` einschalten. Das Betriebsdashboard scannt dann im Hintergrund, auch nach Abmeldung oder Schließen des Browsers. Die Auswahl bleibt bei einem Dienstneustart erhalten. Der Watch-Dienst arbeitet geeignete Issues nacheinander ab, wartet an den vorgeschriebenen Freigaben und endet beim Ausschalten nach dem aktiven Arbeitsschritt. Im manuellen Betrieb startet `samuel run 42` gezielt Issue 42. `samuel watch --once` kann bereits markierte Issues bearbeiten.

SQLite ist eine dateibasierte Datenbank. S.A.M.U.E.L. legt sie beim Einrichten automatisch an. Sie speichert unter anderem, welcher Plan für welches Issue freigegeben wurde, welche Arbeitsschritte begonnen haben und welche Zustände nach einem Neustart noch geklärt werden müssen. Der Issue-Text und die Kommentare liegen im Repository-Dienst. Für die Standardeinrichtung liegt die Hauptdatei auf dem Dockerhost unter `/var/lib/samuel/samuel-state.sqlite3`, im Container unter `/app/data/samuel-state.sqlite3`. Nativ bestimmt `data_dir` den Ort.

Beispiel: Nach der Freigabe von Issue 42 bindet S.A.M.U.E.L. den Versuch an den freigegebenen Plan. Nach einem Neustart prüft es die gespeicherte Bindung, den aktuellen Repositoryzustand und vorhandene Checkpoints. Bei fehlendem oder inkonsistentem Nachweis bleibt die entsprechende Aktion gesperrt. Mit `samuel state status --read-only --json` lässt sich der bestehende Zustand prüfen. Bei vollem Datenträger oder fehlendem Schreibrecht zuerst Platz bzw. Rechte am gemeldeten Pfad prüfen. Bei Beschädigung oder unvollständiger Wiederherstellung den vorhandenen Datenstand sichern und den dokumentierten Restore- und Reconcile-Weg verwenden. Das Kopieren allein der geöffneten Hauptdatei erfasst ausstehende WAL-Daten nicht zuverlässig. [Tabellen, SQL-Schema, Sicherung und Wiederherstellung](../operations/quellen/state-store.md)

## Vier Fragen während eines Auftrags

**Warum wartet der Worker trotz Freigabelabel?** Unter *Workflow* das Issue und den aktuellen Versuch öffnen. Bei der Planfreigabe den bezeichneten Plankommentar und die Entscheidung lesen. Steht sie auf *Angenommen*, im selben Versuch zur nächsten offenen Station gehen. Ist sie abgelehnt, zuerst Planfassung, Akteur und Zustellung prüfen. [Planfreigabe untersuchen](../workflows/plan-approval.md)

<details>
<summary>Produktaufnahme ansehen · Dashboardentscheidung über einen konkreten Plan</summary>

![Dashboardentscheidung über einen konkreten Plan](../../../docs/images/product-captures/approval-positive-2026-10-19.png)

*Die Aufnahme vom 19. Oktober zeigt die angenommene Planfreigabe. Der Verweis auf den Plan erklärt, wofür die Person zugestimmt hat.*

</details>

**Welches Modell hat geantwortet und was kostete der Aufruf?** Unter *LLM & Kosten* Zeitraum und Aufruf prüfen, die Aufgabe dem Versuch zuordnen und Modellkennung sowie gemeldeten Verbrauch lesen. Der ausgewiesene Preis ist eine Schätzung. Ist kein zuordenbarer Aufruf vorhanden, bleibt der Betrag für diesen Auftrag offen. Der [Ranglistenlauf](../assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf) zeigt eine belegte Abweichung zwischen konfigurierter und gemeldeter Modellkennung.

<details>
<summary>Produktaufnahme ansehen · LLM-Ansicht ohne erfasste Aufrufe im dargestellten Zeitraum</summary>

![LLM-Ansicht ohne erfasste Aufrufe im dargestellten Zeitraum](../../../docs/images/product-captures/llm-empty-metering-a29.png)

*In dieser a29-Aufnahme sind die Verbrauchstabellen leer. Daraus lässt sich kein Preis für einen bestimmten Auftrag ablesen.*

</details>

**Warum gibt es noch keinen PR?** Im Versuch unter *Workflow* die Gate-Ergebnisse öffnen. Den ersten fehlgeschlagenen **erforderlichen** Prüfer, seinen Grund und den betroffenen Kandidaten lesen. Nachgelagerte, übersprungene Prüfungen liefern kein eigenes Fehlerurteil. [Gate-Ergebnis einordnen](../assurance/gates.md#ergebnisse-lesen)

<details>
<summary>Produktaufnahme ansehen · Gate-Ergebnisse eines vor dem Pull Request blockierten Laufs</summary>

![Historischer Workflow vor der PR-Anlage mit gesperrtem Pflichtgate](../../../docs/images/product-captures/gate-block-overview-2026-10-05.png)

*Dashboard, Issue-Detail. Aufnahme vom 5. Oktober 2026 mit Produktstand `ce0b3690` und Kandidat `d3c4023f`. Der Lauf ist gesperrt. Die Anzeige nennt `gate_11_not_failed` beim ausgelassenen Healing. Der eigentliche Blocker ist im roten Gatefeld zu sehen. Diese ältere Maske zeigt weder eine aktuelle a60-Aufnahme noch den Freigabefall vom 19. Oktober.*

![Gate-Ergebnisse eines vor dem Pull Request blockierten Laufs](../../../docs/images/product-captures/gate-block-results-2026-10-05.png)

*Im dokumentierten Negativfall vom 5. Oktober sperrte die erforderliche Prüfung `diff_secret_scan`. Der Grund steht beim Prüfer.*

</details>

**Gilt mein geänderter Prompt schon für den nächsten Auftrag?** Unter **Settings** bei einem ausdrücklich geöffneten Entwurf die Vorschau der betroffenen Aufgabenroute und die Promptquelle lesen. Speichern hält die Änderung im Entwurf. Erst **Übernehmen und Betrieb fortsetzen** aktiviert sie. Anschließend die aktive Route kontrollieren. Ob das Modell damit tatsächlich aufgerufen wurde, zeigt der nächste zugehörige Aufruf. [Konfiguration übernehmen](configuration.md#änderungen-im-laufenden-betrieb-übernehmen)

## Benutzer und Automation einrichten

1. Bei einer Erstinstallation die [lokale Administratoraufnahme](../getting-started/install.md) abschließen. Für eine bestehende Installation zuerst alle Clients des bisherigen Schlüsselmodus erfassen. Den expliziten Wechsel erst nach Bereitstellung der neuen Zugänge durchführen.
2. Unter **Einrichtung → 3. Weitere Konten (optional)** kann der Admin ein eingeschränktes Konto für Betrieb und Modellrouting anlegen. Nach der Anmeldung mit diesem Konto ist **Einrichtung** ausgeblendet. Unter **Settings → Modellzugänge** steht der Hinweis zur Anmeldung als Admin. Spezialrollen bestehender Konten bleiben erhalten.
3. Für einen automatisierten Client ein ausdrücklich begrenztes Token verwenden. Sitzungs- und Tokenmetadaten im Identity-Bereich kontrollieren. Bei einem Rollenwechsel oder Verlust betroffene Sitzungen und Zugänge widerrufen. Geschützte Kontoaktionen erfordern eine gültige Dashboard-Sitzung. Schreibanforderungen prüfen zusätzlich das CSRF-Token.
4. Nach dem Cutover zuerst den Zugriff eines normalen Benutzers und dann die vorgesehene Operatorhandlung prüfen. Bei Verlust des lokalen Adminzugangs den dokumentierten Host-Recoveryweg verwenden. [Identity, Cutover und Recovery](../getting-started/quellen/install.md#44-lokale-dashboard-identitäten-und-cutover)

Unter **Settings** die [Funktionsschalter prüfen](feature-flags.md) und den gespeicherten Wert mit dem Verhalten im Auftrag vergleichen. Für die Labels zuerst die richtige gespeicherte SCM-Verbindung prüfen und als Admin unter **Einrichtung → Repository prüfen** die fehlenden Labels ermitteln, ihre Anlage wählen und speichern. Der Abgleich verändert das Zielrepository. Unter *Dead-Letter-Queue* lassen sich fehlgeschlagene Zustellungen lesen. Erst `samuel dlq replay <id>` veröffentlicht ein ausgewähltes Ereignis erneut. [Einstellungen und tatsächliche Wirkungen](quellen/dashboard.md#feature-flags-labels-und-dlq)

Die [Bedienung von Attribution und Aufbewahrung](privacy.md) führt von den Anzeigen zu den zuständigen Entscheidungen.

## Eine Aktion zum Auftrag zurückverfolgen

Vom konkreten Issue im Workflow zur Stage und zum zugehörigen SCM-Objekt wechseln. Bei einer ausstehenden menschlichen Entscheidung den Planbezug oder die Kriterienbindung prüfen. Bei einem unklaren technischen Abbruch [Diagnose](diagnostics.md) statt Neuanlauf wählen. [Dashboard-Handbuch mit Ansichten und Bedienelementen](quellen/dashboard.md#alle-dashboardbereiche)

Als Operator die [Modellroute einstellen](configuration.md). Für den Prompt benötigt ein Admin Zugriff auf die vollständige Konfiguration.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#dashboard-identitäten-und-berechtigungen) |
