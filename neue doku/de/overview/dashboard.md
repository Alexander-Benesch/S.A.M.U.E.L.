# Dashboard, Berechtigungen und Betriebszustand

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Dashboard, Berechtigungen und Betriebszustand**
<!-- /Pfadanzeige -->

Im Issue steht, was das Team ändern möchte. Im Dashboard sieht es, wie weit S.A.M.U.E.L. mit diesem Auftrag gekommen ist. Wenn seit der Veröffentlichung des Plans kein neuer Code auftaucht, kann das ganz unterschiedliche Gründe haben. Vielleicht wartet der Worker auf die Planfreigabe. Vielleicht ist die Freigabe eingegangen, aber eine andere Voraussetzung für die Umsetzung fehlt. Die Workflowansicht zeigt den betroffenen Versuch und den zuletzt erreichten Schritt. Von dort lässt sich die richtige Stelle für die nächste Entscheidung finden.

## Einen Auftrag im Dashboard verfolgen

In **Workflow** einen Auftrag und den betreffenden Versuch öffnen. Der veröffentlichte Plan zeigt, wofür die Freigabe gilt. Die Stufenansicht führt anschließend zu Gates, Akzeptanzkriterien, Testergebnissen und Pull Request. Ein offenes manuelles Kriterium wartet auf eine Entscheidung für diesen Code-Stand. Ein übersprungener Test besitzt noch kein Prüfergebnis. Für den Abschluss den tatsächlich übernommenen Stand im SCM prüfen.

### SCM-Ereignisse und Berechtigungen einordnen

**Activity** zeigt beobachtete SCM-Ereignisse und erlaubt die Auswahl nach Mensch oder Bot. Eine eingerichtete Webhook-Adresse, eine eingegangene Zustellung und die angenommene Planfreigabe sind drei unterschiedliche Befunde. Bei einer fehlenden Aktion im Repository die Rechte für genau diese Operation untersuchen: Ein erfolgreicher Lesezugriff sagt wenig darüber aus, ob der Bot einen Kommentar schreiben oder einen PR anlegen darf.

### Sicherheit und Compliance untersuchen

**Security** zeigt Integritätsereignisse, Schutzregeln und Branchschutz. Bei einer OWASP-Kategorie den konkreten Eintrag öffnen: Auch gewöhnliche erfasste Ereignisse können einer Risikokategorie zugeordnet sein. **Compliance** zeigt die konfigurierte Risikoklasse, Angaben zur Beteiligung und die Frameworklegenden. Damit kann ein Prüfer untersuchen, welche Zuordnung für einen Befund gilt und welche weitergehenden Belege er noch benötigt.

### Modellbetrieb und Qualität vergleichen

In **LLM & Kosten** lassen sich laufende und zuletzt beobachtete Modellaufrufe, Aufgabenrouten, Verbrauch und geschätzte Kosten vergleichen. **LLM Quality** gruppiert zuordenbare Beobachtungen nach Aufgabe, Anbieter und Modell. Fehlen Aufrufe oder lässt sich eine ältere Beobachtung keinem Modell zuordnen, bleibt die Aussage begrenzt. Weder ein Preisvorschlag noch ein Qualitätswert aktiviert eine neue Route.

## Gesundheitszustand und Fehler diagnostizieren

**Status** zeigt passiv den Betriebsmodus, die Gesundheit des Dienstes und die Bereitschaft für konkrete Aufgaben. **Diagnose → Modellzugänge live prüfen** kann auf ausdrückliche Anforderung eines berechtigten Operators aktive Proben mit den wirksamen Modellrouten auslösen. Der Befund gehört zum getesteten Aufruf und Zeitpunkt. Eine angezeigte Modell-ID allein belegt keine erfolgreiche Antwort.

Bei einem blockierten Auftrag zunächst in **Probleme** nach Issue und Kategorie filtern. Dort stehen Diagnosehinweise sowie die zugehörigen Vorkommnisse. In **Logs** lassen sich Meldungen nach Kategorie, Stufe und Text eingrenzen und Metadaten aufklappen. Diese Ansicht zeigt einen begrenzten Ausschnitt. Für die Integritätsprüfung der Auditspur gibt es eine eigene Bedienung.

## Projektbindung und Konfiguration aktivieren

In **Einrichtung** SCM, lokalen Checkout und Modellzugang prüfen und speichern. Beim verwalteten Dockerweg übernimmt der Installer Checkout, Registrierung und Betriebsstart. Für einen separat bereitgestellten Checkout gibt der Installer den passenden Hostaufruf aus. In **Einstellungen** lassen sich gespeicherte und wirksame Einstellungen vergleichen. Im laufenden Betrieb kann ein berechtigter Operator bei Leerlauf Aufgabenrouten und Prompts als gemeinsamen Entwurf prüfen und aktivieren.

### Rollen, Sitzungen und Automation

Der Viewer liest Statusinformationen, der Auditor untersucht Nachweise und der Operator führt die zugelassenen Betriebsaktionen aus. Der Administrator verwaltet Identitäten, Rollen und Sitzungen. Ein Administrator, der selbst aktive Proben ausführen soll, benötigt zusätzlich die passende Betriebsberechtigung. Lokale Sitzungen lassen sich widerrufen. Für automatisierte Zugriffe sind begrenzte Tokens vorgesehen.

### CLI und HTTP-API

Die CLI dient unter anderem dem lokalen Start eines Issue-Auftrags und der Inspektion eines unterbrochenen Versuchs. Die HTTP-API stellt Bedien- und Diagnosefunktionen für autorisierte Clients bereit. Für die Integration die gewünschte Operation, ihre Voraussetzungen und das Ergebnis auswählen. Die CLI arbeitet mit den lokalen Prozessrechten, die API prüft den Zugriff für die jeweilige Route. Ein gültiger Zugang allein genehmigt keinen Plan oder Merge. [CLI nach Aufgabe](../reference/cli.md) · [HTTP-API und Zugangsbedingungen](../reference/api.md)

<details>
<summary>Produktaufnahme ansehen · Workflowansicht mit abgeschlossenen Schritten für Gates, PR und Review sowie nicht ausgeführtem Healing</summary>

![Workflowansicht mit abgeschlossenen Schritten für Gates, PR und Review sowie nicht ausgeführtem Healing](../../../docs/images/product-captures/workflow-merged-stages-2026-10-19.png)

*Reale Abschlussansicht eines dokumentierten Workflows. Sie stammt aus demselben realen Lauf wie die Freigabekarte. Die Anzeige unterscheidet abgeschlossene Schritte von einem nicht erforderlichen Healing-Versuch.* [Herkunft der Abschlussansicht](../operations/quellen/dashboard.md#reale-abschlussansicht-des-positiven-freigabefalls)

</details>

[Dashboard-Dokumentation](../operations/quellen/dashboard.md)

<a id="bereit-für-welchen-schritt"></a>

## Kann der nächste Auftrag starten?

| Beobachtung | Nächste Handlung | Woran ist das Ergebnis erkennbar? |
| --- | --- | --- |
| Das Dashboard antwortet, die Instanz ist im Setup. | In **Einrichtung** das Zielrepository und den Checkout prüfen. Beim verwalteten Docker-Installer den Checkout mit **Prüfen und starten** anstoßen. Ein separat betriebenes OCI-Kit benötigt die im Installationskapitel beschriebene Hostregistrierung. [Projekt einrichten und starten](../getting-started/setup.md) | Der Betriebsstatus zeigt die gebundene Installation im Betriebsmodus. |
| Eine Modell-ID ist gespeichert, die Einsatzbereitschaft der Route ist offen. | Unter **Settings → LLM Task Configuration** die wirksame Route der betroffenen Aufgabe lesen. **Diagnose → Modellzugänge live prüfen** zeigt das Ergebnis für alle fünf Aufgaben. | Der Befund nennt Erfolg oder Fehler des tatsächlich geprüften Aufrufs. Ob die Antwort den Auftrag erfüllt, zeigen anschließend die Kriterien im Workflow. |
| Der Dienst läuft, aber das Issue wartet. | In **Workflow** den aktuellen Versuch öffnen. Bei offener Planfreigabe die bezeichnete Planfassung prüfen, bei offenem manuellen Kriterium den konkreten Kandidaten beurteilen. [Freigaben durchführen](../workflows/plan-approval.md) | Der Workflow zeigt die angenommene Entscheidung oder den konkreten Blockiergrund. Ein Neustart erteilt keine Freigabe. |

## Anwendung und Referenz

[Ansichten und Bedienhandlungen](../operations/dashboard.md) · [Funktionsübersicht](features.md)

[Technisch vertiefen · Dashboarddaten über CLI und API untersuchen](../development/integrations.md#scm-bedienoberflächen-und-laufzeitdaten)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#dashboard-berechtigungen-und-betriebszustand) |
