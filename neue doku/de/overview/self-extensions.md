# Ereignisse und Erweiterungen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Ereignisse und Erweiterungen**
<!-- /Pfadanzeige -->

<a id="self-mode-ereignisse-und-erweiterungen"></a>

Ein Team kann sich über den Fortschritt eines Auftrags benachrichtigen lassen oder ein nachgelagertes Werkzeug anbinden. Entscheidend ist, was der Empfänger mit dem Ereignis anfangen soll. Für eine Nachricht an einen Kanal genügt ein konfigurierter Anschluss. Für einen eigenen Prüfer oder Modellanbieter braucht es einen passenden Adapter.

## Workflowereignisse an Empfänger melden

Eine Meldung im Arbeitskanal kann das Team auf einen Auftrag aufmerksam machen. Wenn etwa die Planfreigabe aussteht, öffnet die zuständige Person das Issue, liest die Planfassung und entscheidet dort mit ihrer eigenen Identität.

Workflowereignisse lassen sich über konfigurierte Benachrichtigungsanschlüsse beispielsweise an Slack, Teams oder eigene Webhooks weitergeben. Diese Anschlüsse sind standardmäßig nicht aktiviert. Der generische Webhook übermittelt Ereignisname, Nutzdaten, Korrelationskennung und Zeitstempel an den eingerichteten Empfänger. Bei einer fehlgeschlagenen Übertragung protokolliert er eine Warnung. Eine zugestellte Nachricht erteilt keine Workflowfreigabe.

### Fehlerhafte Zustellungen gezielt wiederholen

Bei Fehlern in der internen Ereigniszustellung kann der Betreiber die Fehlerwarteschlange untersuchen und eine einzelne Nachricht erneut zustellen. Wiederholte, erfolgreich verarbeitete Nachrichten mit demselben Schlüssel können innerhalb der vorgesehenen Frist erkannt werden. Das erneute Lesen der Auditspur dient der Untersuchung bereits erfasster Ereignisse. Benachrichtigungsanschlüsse (`config/notifications.json`)

### Adapter und externe Consumer erweitern

Für Integrationen bestehen Erweiterungspunkte unter anderem bei Modellanbietern, Gates und strukturellen Codeanalysen. Ihre tatsächlichen Möglichkeiten hängen von den jeweils unterstützten Schnittstellen und Verträgen ab.

Für einen eigenen Modellanbieter, Sprachparser oder Prüfadapter implementieren Entwickler den zugehörigen internen Port und registrieren den Adapter im Produkt. Ein externer Dokumentationsconsumer erhält dagegen einen versionierten, dateibasierten Auftrag und liefert ein validierbares Ergebnis. [Implementierung und Registrierung](../development/extensions.md)

### Changelog und Dokumentationsprojektion

Weitere Werkzeuge dienen der Betriebsdiagnose, der Changelog-Erstellung und der kontrollierten Projektion vorhandener Dokumentation in ein Repository-Wiki.

Bei der Wiki-Projektion bestimmt das Manifest, welche Quellabschnitte ausgegeben werden. Änderungen werden an den maßgeblichen Repositorydateien vorgenommen. Prüfen der Projektion und Veröffentlichung sind getrennte Arbeitsschritte.

Der Changelog fasst Änderungen aus der Git-Historie zusammen. Die mitgelieferte, standardmäßig deaktivierte Dokumentationserweiterung prüft Dateien und Hashwerte eines Inventars für einen bestimmten Commit. Ob die Inhalte fachlich vollständig sind, beurteilen die Verantwortlichen.

### Eine private Installation aktualisieren

Die private Alpha-Installation setzt die vertrauenswürdige Übergabe der Installationsartefakte voraus. Bei einem Versionswechsel zeigt das Dashboard Zielstand, Blockaden und erforderliche Sicherungen. Die Aktivierung am Host bleibt beim Betreiber. Die unabhängige Authentisierung der allerersten Übergabe von Bootstrap und initialer Vertrauenswurzel ist noch offen. Für die Veröffentlichung von Paketen und für die Arbeit im Quellrepository gelten getrennte Identitäten. [Installation](../getting-started/quellen/install.md) · [Versionswechsel und Hostaktivierung](../operations/quellen/container-release-operations.md)

[Self-Mode](../reference/quellen/readme-technical.md#11-self-mode) · [Erweiterungsverträge](../development/quellen/extension-contract.md#zweck-und-produktgrenze)

## Self-Mode für Änderungen am eigenen Produkt

Ein Auftrag kann auch den Quellcode von S.A.M.U.E.L. selbst betreffen. Der Betreiber hat diesen Einsatz bis zur Stabilisierung zurückgestellt. Die [Feature-Seite zum Self-Mode](self-mode.md) erklärt am Beispiel eines Adapters, welche Entscheidungen dabei Menschen treffen.

Beim Einzelstart mit `samuel --self run <Issue-Nummer>` überlagert `.env.agent` die Standardkonfiguration. Der Start prüft standardmäßig den Checkout auf `main`. Das Self-Profil verarbeitet jeweils einen Auftrag mit Akzeptanzkriterien, Planprüfung und menschlicher Freigabe. Nach der PR-Erstellung stößt es kein automatisches Produktreview an. [Self-Konfiguration und Branchprüfung](../reference/quellen/readme-technical.md#11-self-mode)

## Vom eigenen Pull Request zur Installation

Ändert der Worker eine Prüfregel im Governance-Core, gelten für seinen Vorschlag die bereits wirksamen Regeln. Der lokale Vorlauf kann je nach Konfiguration Syntax, Änderungsumfang und erlaubte Pfade prüfen. Die eingebundene Prüfung des Kandidaten und die Regeln für seine Übernahme gelten weiterhin. Auch nach einer Meldung über einen erfolgreichen Merge bleibt die laufende Installation auf ihrem bisherigen Stand, bis der Betreiber den neuen Release aktiviert. So kann der Worker sich selbst weder eine Freigabe noch eine neue Vertrauenswurzel erteilen.

## Anwendung und Referenz

[Erweiterungen und Dokumentausgaben](../development/extensions.md) · [Funktionsübersicht](features.md)

[Technisch vertiefen · Benachrichtigungsanschlüsse konfigurieren und erweitern](../development/extensions.md#ereignisse-an-einen-empfänger-senden)

[Einen Auftrag im Self-Mode starten und überprüfen](../operations/self-betrieb.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#ereignisse-und-erweiterungen) |
