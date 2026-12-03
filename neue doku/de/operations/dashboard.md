# Dashboard, Identitäten und Berechtigungen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Dashboard, Identitäten und Berechtigungen**
<!-- /Pfadanzeige -->

Bei lokaler Anmeldung bestimmt die Rolle, welche Ansichten und Aktionen verfügbar sind. Für eine Untersuchung zuerst die lesende Ansicht wählen, für eine aktive Probe die dafür vorgesehene Berechtigung.


### Dashboard-Konten ab a43

Beim Anlegen eines Kontos wählst du **Admin** oder **Operator**. Der Admin verwaltet die Einrichtung und kann den Betriebsstatus lesen. Der Operator kann die Betriebsansichten lesen, den Modellkatalog aktualisieren und im Leerlauf das Modellrouting bearbeiten. Für Operatoränderungen sind die bereits gebundenen Anbieter des Standard-/Fallback-Routings bzw. der bestehenden Aufgabenroute maßgeblich. Besondere Endpunkt- oder Promptvorgaben bleiben in der Adminverwaltung. Bestehende Spezialrollen behalten ihre Zuordnung.

Für einzelne Modellrouten verwendest du **Settings → LLM Task Configuration → edit**. Für einen ausdrücklich geöffneten Konfigurationsentwurf zeigt **Settings → Operator-Konfiguration** den Bearbeitungsstand. Eine notwendige Passwortbestätigung erscheint bei der Aktion. Übernehmen oder Verwerfen beendet die Bearbeitung; ein Kontowechsel ändert den Betriebsmodus nicht. Bei aktiver Arbeit greift weiterhin die bestehende Leerlaufprüfung.

In v2.0.0a49 kann nach dem Neuladen von **Diagnose** der Knopf **Abmelden** fehlen, obwohl die Sitzung noch gültig ist. Öffne **Settings**. Sobald die Sitzungsdaten geladen sind, ist **Abmelden** wieder erreichbar. Wähle anschließend das gewünschte Konto für die nächste Anmeldung.

## Die passende Ansicht öffnen

Für einen konkreten Auftrag beginnt die Suche bei **Workflow**, mit der Issue-Nummer und dem betreffenden Versuch. Von dort ergibt sich die nächste Ansicht. Ist eine Freigabe fraglich, hilft der Vergleich mit dem Ereignis im Issue. Geht es um einen Modellaufruf, liefert **LLM & Kosten** die erfassten Verbrauchsdaten. Bei einem Problem mit der ganzen Installation sind **Status** und **Self-Check** der bessere Einstieg.

| Ansicht | Aufgabe und Ergebnis |
| --- | --- |
| Status | Version, Betriebsmodus und beobachtete Gesundheit lesen. Bereitschaft und Qualifikation getrennt prüfen. |
| Workflow | Issue und Versuch wählen. Stages, freigegebenen Plan, Gate- und Kriterienergebnisse sowie den PR-Link aufrufen. |
| Activity | SCM-Aktivitäten nach Mensch oder Bot filtern. Zeitpunkt und Akteur mit dem betreffenden Issue vergleichen. |
| Probleme | Bei Stillstand nach Issue, Schweregrad und Kategorie filtern. Den beschriebenen nächsten Prüfweg und die zugehörigen Ereignisse öffnen. |
| Logs | Kategorie, Text oder Level eingrenzen und Metadaten aufklappen. Die Ansicht enthält einen begrenzten Ausschnitt der Auditdaten. |
| LLM & Kosten | Aufrufe, Modellkennung, Verbrauch und Kostenschätzungen zum betrachteten Zeitraum prüfen. |
| LLM Quality | Beobachtete Serien je Aufgabe, Anbieter und Modell lesen. Unzugeordnete Aufrufe und fehlende Daten bleiben erkennbar. |
| Security | Integritätsereignisse, Schutzregeln, Branchschutz und OWASP-Kategorien untersuchen. Kategorie und bestätigter Befund haben unterschiedliche Aussagekraft. |
| Compliance | Attribution, konfigurierte Risikoklasse und Frameworklegenden für die jeweilige Fassung lesen. |
| Einrichtung | SCM, Modelle und Projekt im Setup erfassen, separat testen und ausdrücklich speichern. |
| Settings | Gespeicherte und wirksame Konfiguration, Aufgabenrouten, Rollen, Labels, Fehlerzustellungen und Updatevorbereitung prüfen. |
| Self-Check | Aktive Prüfungen mit passenden Rechten auslösen und für jede geprüfte Route Ergebnis und Zeitpunkt lesen. |

### Diagnosebefunde richtig lesen

Die Workflowansicht unterscheidet den Zustand des Versuchs, das SCM-Label und den tatsächlichen Merge. Unter **Probleme** lassen sich wiederholte Meldungen zu einem Issue gemeinsam untersuchen. Die Ansicht **Logs** zeigt höchstens 200 Einträge und bevorzugt ungelöste Hinweise zur Planfreigabe. Für die Beurteilung einer Übernahme den [Nachweis am konkreten Commit prüfen](../assurance/evidence.md).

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

![Gate-Ergebnisse eines vor dem Pull Request blockierten Laufs](../../../docs/images/product-captures/gate-block-results-2026-10-05.png)

*Im dokumentierten Negativfall vom 5. Oktober sperrte die erforderliche Prüfung `diff_secret_scan`. Der Grund steht beim Prüfer.*

</details>

**Gilt mein geänderter Prompt schon für den nächsten Auftrag?** Unter **Settings** bei einem ausdrücklich geöffneten Entwurf die Vorschau der betroffenen Aufgabenroute und die Promptquelle lesen. Speichern hält die Änderung im Entwurf. Erst **Übernehmen und Betrieb fortsetzen** aktiviert sie. Anschließend die aktive Route kontrollieren. Ob das Modell damit tatsächlich aufgerufen wurde, zeigt der nächste zugehörige Aufruf. [Konfiguration übernehmen](configuration.md#änderungen-im-laufenden-betrieb-übernehmen)

## Benutzer und Automation einrichten

1. Bei einer Erstinstallation die [lokale Administratoraufnahme](../getting-started/install.md) abschließen. Für eine bestehende Installation zuerst alle Clients des bisherigen Schlüsselmodus erfassen. Den expliziten Wechsel erst nach Bereitstellung der neuen Zugänge durchführen.
2. Bei der Ersteinrichtung legt der Admin unter **Einrichtung → Operator-Konto** ein separates Konto für Betrieb und Modellrouting an. Nach der Anmeldung mit diesem Konto ist **Einrichtung** ausgeblendet. Unter **Settings → Modellzugänge** steht der Hinweis zur Anmeldung als Admin. Spezialrollen bestehender Konten bleiben erhalten.
3. Für einen automatisierten Client ein ausdrücklich begrenztes Token verwenden. Sitzungs- und Tokenmetadaten im Identity-Bereich kontrollieren. Bei einem Rollenwechsel oder Verlust betroffene Sitzungen und Zugänge widerrufen. Sensible Aktionen benötigen bei lokaler Sitzung eine frische Anmeldung und Schreibanforderungen CSRF-Schutz.
4. Nach dem Cutover zuerst den Zugriff eines normalen Benutzers und dann die vorgesehene Operatorhandlung prüfen. Bei Verlust des lokalen Adminzugangs den dokumentierten Host-Recoveryweg verwenden. [Identity, Cutover und Recovery](../getting-started/quellen/install.md#44-lokale-dashboard-identitäten-und-cutover)

Unter **Settings** die [Funktionsschalter prüfen](feature-flags.md) und den gespeicherten Wert mit dem Verhalten im Auftrag vergleichen. Für die Labels zuerst die richtige gespeicherte SCM-Verbindung prüfen und als Admin unter **Einrichtung → Repository prüfen** die fehlenden Labels ermitteln, ihre Anlage wählen und speichern. Der Abgleich verändert das Zielrepository. Unter *Dead-Letter-Queue* lassen sich fehlgeschlagene Zustellungen lesen. Erst `samuel dlq replay <id>` veröffentlicht ein ausgewähltes Ereignis erneut. [Einstellungen und tatsächliche Wirkungen](quellen/dashboard.md#feature-flags-labels-und-dlq)

Die [Bedienung von Attribution und Aufbewahrung](privacy.md) führt von den Anzeigen zu den zuständigen Entscheidungen.

## Eine Aktion zum Auftrag zurückverfolgen

Vom konkreten Issue im Workflow zur Stage und zum zugehörigen SCM-Objekt wechseln. Bei einer ausstehenden menschlichen Entscheidung den Planbezug oder die Kriterienbindung prüfen. Bei einem unklaren technischen Abbruch [Diagnose](diagnostics.md) statt Neuanlauf wählen. [Dashboard-Handbuch mit Ansichten und Bedienelementen](quellen/dashboard.md#alle-dashboardbereiche)

Mit dem eingerichteten Operatorkonto [Modellroute und Prompt einstellen](configuration.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#dashboard-identitäten-und-berechtigungen) |
