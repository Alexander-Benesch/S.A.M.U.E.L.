# Mein Auftrag steht

[Handbuch](../index.md) → [Aufträge](index.md) → Störung eingrenzen

**Zuerst lesen, dann handeln.** Öffne im Dashboard **Workflow → Issue-Detail**. Prüfe Projekt, Issue, aktiven Versuch, Plan und letzte bestätigte Aktion. Gibt es einen Kandidaten, vergleiche zusätzlich Vertrag und vollständigen Head mit dem SCM. Ein älterer Kommentar bleibt auch nach einer erfolgreichen Wiederholung sichtbar. Wähle die Zeile, die zum aktuellen Versuch gehört.

| Beobachtung | Zuerst klären |
| --- | --- |
| Noch kein Plan | [Auftragsauswahl und Prüfweg](#start) |
| Modellfehler oder HTTP 402 | [Zugang, Route oder Budget](#modell) |
| `status:approved` ist sichtbar, aber nichts passiert | [Annahme des Plans](#freigabe) |
| Sichtprüfung offen oder Gate 11 rot | [Einzelbefunde trennen](#gate11) |
| PR offen, Review fertig oder CLI meldet Abbruch | [Review und Übernahme](#review) |
| PR gemergt, Issue noch in Arbeit | [Rückmeldung prüfen](#rueckmeldung) |
| Dienst neu gestartet oder Kundensystem antwortete nicht | [Wirkung und Wiederanlauf](#wiederanlauf) |

Für einen kopierten Wortlaut direkt ins [Meldungsverzeichnis](../reference/meldungen.md). Für eine technische Störung den [Fehlerbericht](../operations/debug.md) sichern.

<a id="start"></a>

## Vor dem Plan

- Beim Watch-Betrieb Projektbindung, Betriebsmodus, beobachtetes Repository, offenes Issue, Zuständigkeit und `ready-for-agent` prüfen. Im Einrichtungsmodus wird kein regulärer Auftrag übernommen. Beim Einzelstart keinen parallelen Watch-Auftrag auslösen. `IssueSkipped` anhand des konkreten Grunds lesen.
- `active_plan_requires_explicit_replan` schützt einen vorhandenen Plan. Erst feststellen, ob er gültig ist und lediglich eine Freigabe fehlt. Muss der Plan fachlich ersetzt werden, die angebotene Neuplanung begründen.
- `plan_prerequisite_missing` benennt eine fehlende Voraussetzung. Den vollständigen Plankommentar und den konkreten Zugang, Nachweis oder fehlenden Inhalt prüfen. Keine Freigabe für eine ungeklärte Voraussetzung erteilen.
- `plan_verification_method_unavailable` bedeutet, dass ein verlangter Nachweis wie `[TEST] test_terminabfrage` oder `[IMPORT] lesekreis` im eingerichteten Prüfweg nicht erbracht werden kann. Als Admin unter **Einrichtung → Weitere Projekteinstellungen → Prüfweg für das Projekt** den vorgesehenen Weg prüfen. Projektabhängigkeiten, zulässigen Selektor und [Testwerkzeug](../operations/pytest-toolchain.md) oder einen qualifizierten externen Einzelnachweis bereitstellen. Ein grüner PR-Job allein belegt diesen Einzeltest nicht.
- `plan_verification_policy_changed` meldet eine abweichende Methodenbindung. Aktuelle Methode mit dem Plan vergleichen. Nach Korrektur neu planen, Pflichtkriterium im neuen Plan kontrollieren und diesen menschlich freigeben. Ein inhaltlich notwendiges Kriterium bleibt erhalten.

<a id="modell"></a>

## Modellzugang und Kosten

Bei `llm_provider_unavailable`, `planning fehlgeschlagen (HTTP 402)` oder `planning_retry fehlgeschlagen (HTTP 402)` die betroffene Aufgabe, Zeitfenster und Route ablesen. Bei 402 Guthaben und Ausgabenlimit beim Anbieter prüfen. Eine kurze erfolgreiche Probe reicht als Nachweis für einen gesamten Plan nicht aus.

Für einen Modellwechsel als Operator den gescheiterten Versuch nach Klärung offener Vorgänge unter **Workflow → Versuch beenden** mit Grund beenden. Im Leerlauf unter [Settings → LLM Task Configuration](../operations/quellen/dashboard.md#llm-task-configuration) die betroffene Aufgabe mit **edit** ändern und speichern. Die berechtigte Person prüft die Route unter **Diagnose → Modellzugänge live prüfen**. **Neu planen** mit fachlicher Begründung ausführen. Diese Vorgabe erreicht das Modell. Bei rein technischer Störung genügt „Auftrag unverändert“. Keine Betriebsinterna oder Zugangsdaten eintragen. Im Issue den neuen Plan kontrollieren und menschlich freigeben.

`workflow_budget:state_locked` betrifft den lokalen Datenbankzugriff. Parallele Schreibvorgänge prüfen und ihr Ende abwarten. Bei `workflow_budget:workflow_token_budget_exhausted` Verbrauch, Reservierungen und freigegebenes Limit des Auftrags abgleichen. Im Audit prüfen, ob der Stopp vor dem Aufruf oder beim Verbuchen lag. [Modellbetrieb](../operations/modellbetrieb.md)

<a id="freigabe"></a>

## Hat die Freigabe den richtigen Plan erreicht?

**Workflow → Issue-Detail → Menschliche Planfreigabe** lesen. `durable_approval_valid` bestätigt die Bindung an den aktuellen Plan. Keine erneute Freigabe nötig. Den nächsten Schritt prüfen.

Bei `plan_approval_authority_missing` fehlt diese Bestätigung. Plan, Rechte, eingerichteten Kanal und `status:plan` prüfen. Nur bei tatsächlich fehlender gültiger Freigabe und vorgesehenem menschlichem Weg darf die berechtigte Person ein verfrühtes `status:approved` entfernen und nach dem Planlabel neu setzen. Alternativ genau `ok` oder `/approve` über den eingerichteten SCM-Webhook verwenden. Bei unklarer Beleglage erst den Zugriff auf die Nachweise klären. Der Erfolg ist die **angenommene Freigabe für diese Planfassung**. [Freigabewege](plan-approval.md)

<a id="gate11"></a>

## Gate 11 und offene Sichtprüfung

`Workflow-Versuch beendet` bezeichnet den genannten Versuch. Lies Ergebnis, Fehlerphase, Grund, Vertrag und Kandidat. `GateEvaluationCompleted` besagt, dass die Auswertung vorliegt. Prüfe `blocked`, die Pflichtgates und jedes einzelne Kriterium. Ein weiterer Befund im selben Lauf kann unabhängig entstanden sein.

| Was du liest | Was du jetzt tust |
| --- | --- |
| Nur `manual_pending` bei erfüllten übrigen Voraussetzungen, aktiver Wartezustand | Ergebnis am genannten Kandidaten prüfen. Erst nach tatsächlicher Erfüllung den fertig angebotenen `/samuel accept … --contract … --head …`-Kommentar als berechtigte Person verwenden. Anschließend den Nachweis für genau dieses Kriterium, diesen Vertrag und Head kontrollieren. |
| `(failed, manual_pending)` oder `bound_healing:automatic_failure_with_manual_pending` | Automatischer Befund und offene Sichtprüfung bestehen gleichzeitig. Der Versuch ist beim genannten Blockiergrund gesperrt. Kein automatischer Reparaturversuch. Zuerst die beanstandeten automatischen Kriterien lesen. Die Sichtprüfung hebt den Fehler nicht auf. |
| `bound_healing:test_failure_with_manual_pending` | Die betroffenen automatischen Befunde sind vom Typ TEST. Selektor, Exitcode, erste Fehlermeldung, Abhängigkeiten und ausgeführte Revision prüfen. Einen Ladefehler von einer gescheiterten fachlichen Erwartung trennen. |
| `bound_healing:gate_11_evidence_error` | Die Auswertung selbst ist gestört. Vertrag, Freigabe und Nachweise am selben Kandidaten prüfen. Keine Aussage über die Korrektheit des Codes ableiten. |
| `bound_healing:gate_11_not_failed` | Es fehlt der für diese Reparatur erforderliche eindeutige Gate-11-Fehlschlag. Den tatsächlich fehlgeschlagenen Pflichtbefund suchen. |
| `no_parseable_patches` | Aus der Antwort konnte keine anwendbare Änderung gewonnen werden. Auftrag, erlaubte Dateien, belegte Stellen und Antwortgrenzen untersuchen. Stand im SCM vor jeder Wiederholung vergleichen. |

**Beispiel Farbauswahl.** Vier Schaltflächen sollen den Hintergrund wechseln. Prüfe ein `DIFF` pro geforderter Datei gegen Basis und Head. War eine Schaltfläche schon vor dem Auftrag da, kann ihr Text gefunden werden, obwohl die Datei unverändert blieb. `GREP` für „Braun“ oder „Standard“ beweist weder einen Klick noch die Position. Umgekehrt kann eine andere Schreibweise den Texttest scheitern lassen. Erst der Einzelbefund sagt, welches Kriterium betroffen ist. Für die spätere Sichtprüfung alle vier Schaltflächen am richtigen Head bedienen, die Position unten rechts und die Rückkehr zum ursprünglichen Hintergrund prüfen.

Bei einem gescheiterten Versuch offene Vorgänge klären, angebotene Endaktion verwenden, Ursache beheben und ausdrücklich neu planen. Im Ersatzplan die benötigten Änderungen von bereits vorhandenem Verhalten unterscheiden. Erneut menschlich freigeben. Erfolg erst anhand der neuen [Kriterienergebnisse](../assurance/acceptance.md) und Pflichtgates feststellen. Keine freie Wiederholung einzelner Stufen.

<a id="review"></a>

## Review und Übernahme

`PRCreated` belegt die Anlage eines Pull Requests. `ReviewCompleted` verlangt einen Blick auf Entscheidung und Befunde. Bei `ReviewBlocked` die Beanstandungen am geprüften Head klären. Neue oder geänderte Tests müssen tatsächlich am geforderten Objekt prüfen. Bei einem Kommentarfehler Veröffentlichung und fachliches Urteil getrennt nachlesen. Ein fehlender Kommentar erteilt keine Freigabe.

Der CLI-Einzelstart kann auch nach PR-Anlage einen zugehörigen blockierten oder abgebrochenen Versuch mit Exitcode 1 melden. Exitcode 0 allein ist keine Merge-Bestätigung. Im SCM Zielbranch, Head, Pflichtjobs und Rechte prüfen. Bei `MergeOutcomeUnknown` den PR und den Zielbranch zurücklesen, bevor eine erneute Wirkung ausgelöst wird. [Review und Merge](review.md)

<a id="rueckmeldung"></a>

## Warum steht nach dem Merge noch status:wip?

Der bestätigte Merge, das Schließen des Issues und die Verarbeitung der Rückmeldung sind getrennte Tatsachen. PR, Merge-Commit im Zielbranch, Issuezustand und Einträge zum gleichen Auftrag prüfen. `activity_poll: disabled` zeigt eine abgeschaltete optionale Aktivitätsabfrage. Der normale Ready-Scan ersetzt eine fehlende Merge-Rückmeldung nicht. Prüfe die Zustellung über den eingerichteten Webhook. Bei Gitea ist auch die optionale Aktivitätsabfrage über `scm_activity_polling` möglich. Der GitHub-Adapter meldet bei aktiviertem Schalter [`activity_poll: unsupported`](../reference/meldungen.md#meldung-activity-poll-unsupported). Das normale Abfragen der Labels bleibt davon getrennt. Bei frischer Einrichtung den Rückweg vor dem ersten Auftrag einrichten.

Bei `BUSY` mit `status:wip` vor dem Moduswechsel aktive Arbeit und offene Wirkungen klären. Keine Sperre durch Umetikettieren oder Schließen ungeprüfter Arbeit umgehen. Nach der regulären Verarbeitung Kommentar, Issuezustand und Statuslabel einzeln im SCM kontrollieren. Bei fehlender Bestätigung den Widerspruch mit Uhrzeit und Revision melden.

<a id="wiederanlauf"></a>

## Nach Neustart oder Zeitüberschreitung

Als Operator zuerst `samuel recovery inspect ISSUE` für das betroffene Issue verwenden, wobei `ISSUE` durch die Nummer ersetzt wird. Nach einem unterbrochenen Push oder einer PR-Anlage Remote-Head und PR nachlesen. `samuel resume list --json` und `samuel resume inspect CHECKPOINT_KEY --json` zeigen technische Zwischenstände. Nur einen ausdrücklich fortsetzbaren, passenden Stand [gebunden fortsetzen](recovery.md#resume). Ein neuer fachlicher Plan und eine technische Fortsetzung sind verschiedene Aktionen. Bei Konflikt Ansicht und Version neu lesen.

[Diagnose und Projektprüfung](../operations/diagnostics.md) · [Fehlerbericht und DEBUG](../operations/debug.md) · [Meldungen A–Z](../reference/meldungen.md) · [Ende und Neuplanung](recovery.md)
