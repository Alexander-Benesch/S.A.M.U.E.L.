# Adapterverträge im Produkt

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **Adapterverträge im Produkt**
<!-- /Pfadanzeige -->

Ein Port beschreibt, welche Daten eine Komponente annimmt und welches Ergebnis der Aufrufer erwarten darf. Die Python-Schnittstellen liegen in `samuel/core/ports.py`. Für einen neuen Produktadapter ist der Klassenname unten die Fundstelle im Checkout. Ein externer Prozess verwendet hingegen den [dateibasierten Erweiterungsvertrag](../development/quellen/extension-contract.md).

## Modellantworten

`ILLMProvider.complete(messages, **kwargs)` erhält die Nachrichtenliste und aufrufspezifische Optionen. Der Adapter liefert eine `LLMResponse` aus `samuel/core/types.py`. Zum Antworttext kommen das tatsächlich gemeldete Modell, Abbruchgrund und Laufzeit. Bei berichteter Nutzung enthalten die Zähler Eingabe- und Ausgabetokens sowie gegebenenfalls Cache- und Reasoning-Tokens. Fehlen belastbare Verbrauchsdaten, kennzeichnet der Adapter dies mit `usage_reported=False`.

`estimate_tokens(text)` liefert eine Schätzung für die Planung. Die Eigenschaft `context_window` gibt die Kontextgröße an. Optionale Fähigkeiten meldet `capabilities`; die Vorgabe ist eine leere Menge. Die [Anleitung zum Modellanbieter](../development/model-provider.md) führt durch Registrierung, Tests und Prüfung der tatsächlich verwendeten Route.

## Codekontext und Patches

| Port | Eingaben | Ergebnis und Verwendung |
| --- | --- | --- |
| `ISkeletonBuilder.extract(file)` | Dateipfad als `Path`; `supported_extensions` bezeichnet unterstützte Endungen. | Liste von `SkeletonEntry` mit Symbolname, Art, Datei und Zeilenbereich. Der Worker kann die relevanten Stellen nachladen. |
| `IPatchApplier.apply(file, patches)` | Zieldatei und Liste strukturierter Bearbeitungen. | Das Ergebnis ist adapterspezifisch. `validate(file, content)` liefert einen booleschen Wert für den zu prüfenden Inhalt. |
| `IQualityCheck.run(file, content, skeleton)` | Pfad, Text und Strukturinformationen einer Datei. | Dateibezogenes Ergebnis des registrierten Prüftyps. Die Bindung an Dateiendungen erfolgt über die Qualitätsregistry. |

[Eine Sprache für den Codekontext ergänzen](../development/extensions.md#eine-sprache-für-den-codekontext-ergänzen)

## Prüfadapter und externe Ausführung

`IExternalGate.run(context)` erhält einen `GateContext` mit Issue, Branch, geänderten Dateien und Diff. Soweit vorhanden bezeichnet `subject` den geprüften Kandidaten. Das Ergebnis `GateResult` nennt die Prüfung, Ergebnis und Grund. Bei der Auswertung sind auch Ausführungsstatus, Kandidatenbindung und die Entscheidungskraft im aktiven Profil maßgeblich. Eine übersprungene Prüfung kann keinen erfolgreichen Lauf belegen. [Einen Prüfadapter ergänzen](../development/extensions.md#einen-prüfadapter-ergänzen)

Für CI-Beobachtungen liest `ISCMCheckEvidenceReader.read_check_evidence(reference)` eine bestehende Laufreferenz und liefert eine `SCMCheckObservation`. Für eine ausdrücklich beauftragte Ausführung gelten andere Parameter und Zustände:

| Methode von `IExecutionProvider` | Bedeutung für den Aufrufer |
| --- | --- |
| `dispatch(request)` | Einen gebundenen `VerificationRequest` einmal übergeben. Der Rückgabewert `ProviderDispatchResult` beschreibt den Auftragszustand. |
| `reconcile(request, reference)` | Nach unklarem Versand den Lauf desselben Requests suchen. Die Laufreferenz darf hier fehlen. Ein erneuter Versand könnte einen zweiten Lauf erzeugen. |
| `read_evidence(request, reference)` | Für den zugeordneten Lauf gebundene `ProviderEvidence` lesen. Während der Ausführung ist `None` zulässig. |

[Anschlüsse, Nachweisgrenzen und Betriebsstatus](../development/integrations.md)

## Versionsverwaltung, Ereignisse und Audit

- **Git und Pull Requests.** In `IVersionControl` liefert `compare_commits(base_sha, head_sha, *, max_diff_bytes)` den Vergleich für zwei konkrete Revisionen mit einer expliziten Größengrenze. `get_pr_revision(pr_id)` liefert den Revisionsbezug des Pull Requests. Für die Übernahme ist `merge_pr_expected(pr_id, *, expected_head_sha)` vorgesehen. Die Unterstützung der erwarteten Revision ist beim jeweiligen SCM-Adapter zu prüfen.
- **Benachrichtigungen.** `INotificationSink.notify(event)` übergibt ein Ereignis an einen Empfänger. Die Methode liefert keinen fachlichen Freigabenachweis. [Empfänger konfigurieren und testen](../development/extensions.md#ereignisse-an-einen-empfänger-senden)
- **Audit.** `IAuditSink.write(event)` schreibt ein Ereignis. `query(query)` nimmt eine `AuditQuery` entgegen und liefert die passenden Einträge als Liste. Wie daraus ein Nachweis für einen konkreten Änderungsstand wird, erklärt die [Audit-Anleitung](../assurance/evidence.md).

[Implementierungsreferenz der Core-Verträge](../development/module/vertraege.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#adapterverträge-im-produkt) |
