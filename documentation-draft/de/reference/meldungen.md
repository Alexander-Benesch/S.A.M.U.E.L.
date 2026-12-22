# Meldungen von A bis Z

[Mein Auftrag steht](../workflows/stopp.md) · [SAM-, G- und F-Kennungen](diagnosecodes.md) · [Technische Gründe](gruende.md) · [Fehlerbericht](../operations/debug.md)

Hier stehen 180 Suchtexte aus Bedienung, Planung, Prüfung und Betrieb. Darunter sind alle 104 im Ereignismodul benannten Ereignistypen. Eine Definition belegt weder Versand noch erfolgreiche Verarbeitung. Die Beispiele erläutern die Einordnung. Sie sind keine Laufprotokolle. Bei einem unbekannten Fremdtext die umgebende Produktmeldung, Phase und Revision prüfen.

[0](#gruppe-0) · [A](#gruppe-a) · [B](#gruppe-b) · [C](#gruppe-c) · [D](#gruppe-d) · [E](#gruppe-e) · [F](#gruppe-f) · [G](#gruppe-g) · [H](#gruppe-h) · [I](#gruppe-i) · [L](#gruppe-l) · [M](#gruppe-m) · [N](#gruppe-n) · [O](#gruppe-o) · [P](#gruppe-p) · [Q](#gruppe-q) · [R](#gruppe-r) · [S](#gruppe-s) · [T](#gruppe-t) · [U](#gruppe-u) · [W](#gruppe-w) · [Z](#gruppe-z)

<a id="gruppe-0"></a>

## Kombinationen

<a id="meldung-failed-manual-pending"></a>

### (failed, manual_pending)

**Gate-Zusammenfassung** · Prüfer und Operator

Unter den offenen Pflichtkriterien findet sich mindestens ein fehlgeschlagenes und mindestens ein manuell ausstehendes. Diese Statusliste verrät keine Einzelursache.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Die Kriterien getrennt öffnen. Automatischen Fehler klären und den fachlichen Gegenstand ansehen. Danach die zum laufenden oder beendeten Versuch passende Aktion wählen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Suchvarianten · Mein Auftrag steht fehlgeschlagen manuelle Abnahme ausstehend

Quelle `samuel/slices/pr_gates/gates.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-a"></a>

## A

<a id="meldung-acfailed"></a>

### ACFailed

**Ereignis · Prüfung** · Prüfer und Operator

Für ein einzelnes Akzeptanzkriterium fehlt der erfolgreiche Nachweis. Das Ereignis allein unterscheidet einen fehlenden Beleg noch nicht von einer tatsächlich fehlgeschlagenen Prüfung.

- **Einordnung** · Das Kriterium gehört zu einem konkreten Vertrag und Kandidaten. Bei einem Pflichtkriterium kann Gate 11 sperren.
- **Nächster Schritt** · Kriterien-ID, Typ, `status`, `reason` und den Einzelbeleg lesen. Bei `missing_evidence` zuerst den erforderlichen Nachweis klären.
- **Erfolgskontrolle** · Das Pflichtkriterium muss für denselben Vertrag und Head einen gültigen positiven Befund haben. Ein anderer Head braucht neue Nachweise.
- **Beispiel** · Fehlt der Testbeleg, ist offen, ob der Test überhaupt lief. Ein dokumentierter fehlgeschlagener Test ist ein anderer Befund.

Quelle `samuel/core/events.py:360` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-achtung-http-überträgt-anmeldedaten-und-sitzungen-unverschlüsselt"></a>

### Achtung: HTTP überträgt Anmeldedaten und Sitzungen unverschlüsselt.

**Installer · Netz** · Betreiber

Der Browserzugang ist auf diesem Weg unverschlüsselt.

- **Einordnung** · Direkter HTTP-Zugriff wurde gewählt.
- **Nächster Schritt** · Netzfreigabe bewusst begrenzen. Bei ungeeignetem Netz lokalen Zugang mit SSH oder einen geschützten Reverse-Proxy wählen.
- **Erfolgskontrolle** · Erwartete Adresse und Port sowie die tatsächliche Erreichbarkeit prüfen.
- **Beispiel** · Ein zweiter Rechner im Testnetz öffnet die gewählte Hostadresse.

Suchvarianten · ohne Zertifikat Direktzugriff LAN

Quelle `tools/samuel-container` · [Anleitung – Installation und Erstanmeldung](../getting-started/install.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-acmanualpending"></a>

### ACManualPending

**Ereignis · Prüfung** · Prüfer und Operator

Ein manuelles Kriterium wartet auf gültige menschliche Bestätigung.

- **Einordnung** · Das Einzelkriterium ist offen. Der Gesamtversuch kann gleichzeitig gesperrt sein.
- **Nächster Schritt** · Die übrigen Kriterien und den aktuellen Wartepunkt prüfen. Nur die dort angebotene Aktion für den tatsächlich geprüften Stand verwenden.
- **Erfolgskontrolle** · Je Pflichtkriterium muss der passende Nachweis am aktuellen Vertrag und Head angenommen worden sein.
- **Beispiel** · Bei `(failed, manual_pending)` zuerst den automatischen Einzelbefund klären. Eine Sichtprüfung behebt ihn nicht.

Quelle `samuel/core/events.py:367` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-active-plan-requires-explicit-replan"></a>

### active_plan_requires_explicit_replan

**Planungsgrund** · Planverantwortliche Person

Für das Issue besteht ein aktiver Plan. Ein erneuter gewöhnlicher Planungsstart würde mit ihm kollidieren.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Den vorhandenen Plan prüfen. Nur für einen gewünschten Ersatz die angebotene Neuplanung mit konkreter Begründung verwenden.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/workflow_recovery.py` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-disabled"></a>

### activity_poll: disabled

**Watch · SCM-Rückmeldung** · Operator

Die optionale Aktivitätsabfrage ist ausgeschaltet.

- **Einordnung** · Die normale Labelabfrage ist davon unabhängig.
- **Nächster Schritt** · Bei einem externen Merge die Webhookzustellung oder bei Gitea den Schalter `scm_activity_polling` prüfen.
- **Erfolgskontrolle** · Merge im Zielbranch und Eingang der dazugehörigen Rückmeldung getrennt kontrollieren.
- **Beispiel** · Watch erkennt ein Ready-Label. Daraus folgt noch keine Rückmeldung über einen späteren Merge.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-failed"></a>

### activity_poll: failed

**Watch · SCM-Rückmeldung** · Operator

Die Aktivitätsabfrage ist mit einem Fehler abgebrochen.

- **Einordnung** · Auch nach einer teilweisen Weitergabe kann der Versuch fehlschlagen. Nullwerte schließen eine frühere Wirkung nicht aus.
- **Nächster Schritt** · Den ersten Fehler und `activity_error` geschützt prüfen. Vor einer Wiederholung bereits beobachtete Ereignisse und den SCM-Stand abgleichen.
- **Erfolgskontrolle** · Beim nächsten regulären Abruf Zeitbereich, Zähler und Speicherung des Abfragestands kontrollieren.
- **Beispiel** · Ein Verbindungsfehler beim Abruf lässt die Übernahme eines PR im SCM offen.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-interval-skip"></a>

### activity_poll: interval_skip

**Watch · SCM-Rückmeldung** · Operator

Seit dem gespeicherten Abfragestand ist das eingestellte Intervall noch nicht verstrichen.

- **Einordnung** · In diesem Durchlauf findet keine neue Aktivitätsabfrage statt.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei längerer Wartezeit die Uhr und das konfigurierte Abfrageintervall prüfen.
- **Erfolgskontrolle** · Den nächsten fälligen Abruf und die zugehörigen Ereignisse kontrollieren.
- **Beispiel** · Zwei kurz aufeinanderfolgende Scans lösen nicht zwingend zwei SCM-Abfragen aus.

Quelle `samuel/slices/watch/activity.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-no-scm"></a>

### activity_poll: no_scm

**Watch · SCM-Rückmeldung** · Operator

Für die Abfrage steht kein SCM-Adapter bereit.

- **Einordnung** · Der Dienst kann die Repository-Aktivität auf diesem Weg nicht lesen.
- **Nächster Schritt** · Projektauswahl und SCM-Anbindung prüfen. Vor dem nächsten Scan klären, welche weiteren Vorgänge er bearbeiten kann.
- **Erfolgskontrolle** · Das richtige Repository ist erreichbar und beim nächsten vorgesehenen Scan steht die Anbindung zur Verfügung.
- **Beispiel** · Ein Abruf ohne Adapter erlaubt keine Aussage darüber, ob ein PR geschlossen wurde.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-ok"></a>

### activity_poll: ok

**Watch · SCM-Rückmeldung** · Operator

Die Abfrageroutine hat ihren Durchlauf beendet.

- **Einordnung** · Die Abfrage kann leer sein. `activity_forwarded` zählt Aufrufe zur Weitergabe. Die erfolgreiche Verarbeitung beim Empfänger bleibt gesondert zu prüfen.
- **Nächster Schritt** · `activity_since`, `activity_observed`, `activity_forwarded`, `activity_deduplicated` und `activity_cursor_saved` vergleichen.
- **Erfolgskontrolle** · Eingang am erwarteten Empfänger und zugehörigen PR und Commit nachlesen.
- **Beispiel** · Bei `activity_cursor_saved=false` kann der nächste Scan erneut denselben Zeitraum berücksichtigen.

Quelle `samuel/slices/watch/activity.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-activity-poll-unsupported"></a>

### activity_poll: unsupported

**Watch · SCM-Rückmeldung** · Operator

Die Aktivitätsabfrage ist eingeschaltet, doch der Adapter bietet diese Funktion nicht an.

- **Einordnung** · Gitea unterstützt diese Abfrage. Für GitHub ist der Webhook der Rückweg für externe Merge-Ereignisse.
- **Nächster Schritt** · Den eingerichteten Webhook und seine Zustellung prüfen. Die erfolgreiche Labelabfrage ist dafür kein Nachweis.
- **Erfolgskontrolle** · Das gemeldete Ereignis gehört zum passenden Repository, PR und Commit. Den Zielbranch getrennt prüfen.
- **Beispiel** · Der GitHub-Adapter kann Ready-Labels lesen, obwohl er für die Aktivitätsabfrage `unsupported` meldet.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-acverified"></a>

### ACVerified

**Ereignis · Prüfung** · Prüfer und Operator

Ein einzelnes Akzeptanzkriterium wurde als erfüllt erfasst.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Andere Pflichtkriterien und den geprüften Stand getrennt ansehen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:353` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-auditevent"></a>

### AuditEvent

**Ereignis · Betrieb** · Operator

Allgemeiner Ereignistyp für einen Audit-Eintrag.

- **Einordnung** · Eine interne Beobachtung betrifft den Verarbeitungspfad.
- **Nächster Schritt** · Kategorie, konkreten Ereignisnamen und Inhalt des Eintrags lesen.
- **Erfolgskontrolle** · Die tatsächlich erreichte Folgestufe am selben Vorgang prüfen.
- **Beispiel** · Ein technischer Rückgabewert lässt das fachliche Ergebnis offen.

Quelle `samuel/core/events.py:572` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-authorityreconcilerequired"></a>

### AuthorityReconcileRequired

**Ereignis · Wiederanlauf** · Operator

Der gespeicherte Autorisierungsstand reicht für eine sichere Reparatur oder Fortsetzung nicht aus.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Die angezeigte Klärung des gespeicherten Zustands durchführen, bevor der Lauf fortgeführt wird.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:211` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-b"></a>

## B

<a id="meldung-bound-healing-ambiguous-failed-criteria"></a>

### bound_healing:ambiguous_failed_criteria

**Wiederanlauf** · Operator

Die Befunde liefern kein einzelnes eindeutig bearbeitbares Kriterium. Alle Ergebnisse abgleichen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-attempt-store-error"></a>

### bound_healing:attempt_store_error

**Wiederanlauf** · Operator

Der Reparaturversuch konnte nicht zuverlässig verwaltet werden. Vor einer Wiederholung den gespeicherten Stand prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-authority-reconcile-required"></a>

### bound_healing:authority_reconcile_required

**Wiederanlauf** · Operator

Eine Abstimmung des Autorisierungsstands steht aus. Zustandsabgleich prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-authority-store-unavailable"></a>

### bound_healing:authority_store_unavailable

**Wiederanlauf** · Operator

Der Autorisierungsspeicher ist nicht verfügbar. Betriebszustand prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-automatic-failure-with-manual-pending"></a>

### bound_healing:automatic_failure_with_manual_pending

**Workflow-Grund** · Prüfer und Operator

Ein menschlicher Nachweis ist offen und auch automatische Kriterien sind beanstandet. Mindestens eines dieser automatischen Kriterien hat einen anderen Typ als TEST.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Die automatischen Kriterien einzeln prüfen, dann den fachlichen Gegenstand kontrollieren. Für den gesperrten Versuch die angebotene Wiederanlaufanleitung verwenden.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Suchvarianten · Mein Auftrag steht Gate 11 blockiert blocked automatischer Fehler manuell offen

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-disabled"></a>

### bound_healing:disabled

**Wiederanlauf** · Operator

Die gebundene Reparatur ist deaktiviert. Konfiguration und erlaubte Bedienwege prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-error"></a>

### bound_healing:error

**Wiederanlauf** · Operator

Ein Kriterium meldet einen technischen Fehler. Den Prüfweg untersuchen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-gate-11-evidence-error"></a>

### bound_healing:gate_11_evidence_error

**Wiederanlauf** · Operator

Die Nachweisauswertung meldet einen technischen Fehler. Vertrag und Einzelbefunde prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-gate-11-not-failed"></a>

### bound_healing:gate_11_not_failed

**Wiederanlauf** · Operator

Kein eindeutiger Fehlschlag des erforderlichen Gate 11. Tatsächliches Pflichtgate prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-invalid-acceptance-evidence"></a>

### bound_healing:invalid_acceptance_evidence

**Wiederanlauf** · Operator

Einzelbefunde haben eine ungültige Form. Erzeuger und Stand prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-llm-error"></a>

### bound_healing:llm_error

**Wiederanlauf** · Operator

Der Modellaufruf ist gescheitert. Ersten Anbieterbefund untersuchen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-llm-response-truncated"></a>

### bound_healing:llm_response_truncated

**Wiederanlauf** · Operator

Die Antwort wurde abgeschnitten. Antwortgrenze und Umfang prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-manual-pending"></a>

### bound_healing:manual_pending

**Wiederanlauf** · Operator

Ein manueller Befund verhindert die automatische Reparatur. Den gesamten Gatebefund vom reinen Wartezustand unterscheiden.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-missing-acceptance-evidence"></a>

### bound_healing:missing_acceptance_evidence

**Wiederanlauf** · Operator

Einzelbefunde fehlen. Vertrag und Kriterienergebnisse prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-missing-evidence"></a>

### bound_healing:missing_evidence

**Wiederanlauf** · Operator

Kriteriennachweis fehlt. Herkunft und Zuordnung prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-missing-gate-results"></a>

### bound_healing:missing_gate_results

**Wiederanlauf** · Operator

Die Liste der Gate-Ergebnisse fehlt. Vollständigkeit des Prüflaufs klären.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-multiple-required-gate-failures"></a>

### bound_healing:multiple_required_gate_failures

**Wiederanlauf** · Operator

Mehrere Pflichtgates melden Fehler. Zuerst den frühesten relevanten Befund untersuchen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-mutation-authority-invalid"></a>

### bound_healing:mutation_authority_invalid

**Wiederanlauf** · Operator

Die Änderungsberechtigung ist ungültig. Bindung und Prüfgegenstand vergleichen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-mutation-authority-missing"></a>

### bound_healing:mutation_authority_missing

**Wiederanlauf** · Operator

Die erforderliche Autorisierung der Änderung fehlt. Ursprüngliche Bindung prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-no-llm"></a>

### bound_healing:no_llm

**Wiederanlauf** · Operator

Ein Modellzugang für die Reparatur fehlt. Aufgabenroute prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-not-applicable"></a>

### bound_healing:not_applicable

**Wiederanlauf** · Operator

Ein Kriterium ist nicht anwendbar. Geltungsbereich und Vertrag prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-repeated-failure"></a>

### bound_healing:repeated_failure

**Wiederanlauf** · Operator

Nach einer Reparaturrunde bleibt ein Fehler. Alten und neuen Kandidaten vergleichen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-test-failure-with-manual-pending"></a>

### bound_healing:test_failure_with_manual_pending

**Workflow-Grund** · Prüfer und Operator

Gate 11 blockiert. Ein manueller Nachweis steht aus und mindestens ein automatischer TEST ist fehlgeschlagen, fehlerhaft oder ohne Nachweis. In diesem Zweig betreffen alle so beanstandeten automatischen Kriterien den Typ TEST. Es beginnt keine automatische Reparatur.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Testname, Runner, Exitcode und bereinigten Ausgabeausschnitt am selben Kandidaten prüfen. Umgebungsfehler und fachliche Abweichung getrennt beheben. Nach beendetem Versuch den vorgesehenen Replan verwenden, den Ersatzplan erneut freigeben.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Suchvarianten · Mein Auftrag steht Gate 11 blockiert blocked automatischer Fehler manuell offen

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-bound-healing-token-budget-exhausted"></a>

### bound_healing:token_budget_exhausted

**Wiederanlauf** · Operator

Die Reparatur überschreitet die Tokenvorgabe. Verbrauch und Grenze prüfen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Keine freie Wiederholung. Im aktuellen Versuch Sperrgrund und erlaubte Aktion prüfen. Nur am zulässigen Folgestand die Kriterien erneut beurteilen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/slices/healing/bound.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#gate11) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-branch-rebase-required"></a>

### branch_rebase_required

**Prüfung** · Prüfer und Operator

Der Branch ist gegenüber der Basis zurückgefallen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Historie und zulässige Aktualisierung klären. Nach Headwechsel Nachweise erneut prüfen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-branchcreated"></a>

### BranchCreated

**Ereignis · Umsetzung** · Operator und Entwickler

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet das Anlegen eines Branches.

- **Einordnung** · Der Worker arbeitet im freigegebenen Änderungsumfang.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei Bedarf Branchname und Ausgangsstand im SCM prüfen.
- **Erfolgskontrolle** · Branch und Commit im SCM mit erlaubtem und tatsächlichem Diff vergleichen.
- **Beispiel** · Ein vorhandener Commit kann auch zu einem abgebrochenen Versuch gehören.

Quelle `samuel/core/events.py:704 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-branchdeleted"></a>

### BranchDeleted

**Ereignis · Umsetzung** · Operator und Entwickler

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet das Löschen eines Branches.

- **Einordnung** · Der Worker arbeitet im freigegebenen Änderungsumfang.
- **Nächster Schritt** · Bei unerwarteter Meldung Branch, Akteur und zusammengehörigen Auftrag prüfen.
- **Erfolgskontrolle** · Branch und Commit im SCM mit erlaubtem und tatsächlichem Diff vergleichen.
- **Beispiel** · Ein vorhandener Commit kann auch zu einem abgebrochenen Versuch gehören.

Quelle `samuel/core/events.py:709 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-branchschutz-bestätigt"></a>

### Branchschutz bestätigt

**Diagnose · Hinweis** · Admin

Für dieses Ziel liegt ein getrennt ermittelter Nachweis vor. Dem Runtime-Bot fehlen eigene Leserechte.

- **Einordnung** · Der Bericht verwendet einen passenden zeitlich gültigen Nachweis.
- **Nächster Schritt** · Keine Aktion nötig, solange Ziel und Nachweis aktuell sind. Nach Ablauf oder Zielwechsel unter Diagnose den Branchschutz erneut prüfen.
- **Erfolgskontrolle** · Ziel und Prüfzeit stimmen. Das Zeitfenster beträgt hier eine Stunde.
- **Beispiel** · Ein geprüfter Branch kann mit einem Leserechtehinweis erscheinen.

Suchvarianten · Branch-Protection Release Token Prüfzugang separat geprüft

Quelle `samuel/server.py` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-busy"></a>

### BUSY

**Auftrag** · Operator

Ein Wechsel kann wegen offener Arbeit blockiert sein.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Angezeigtes Issue und externe Wirkungen klären. Nur im zulässigen Zustand wechseln.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/cli.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-c"></a>

## C

<a id="meldung-candidate-file-too-large"></a>

### candidate_file_too_large

**Prüfung** · Prüfer und Operator

Eine Kandidatendatei überschreitet das Prüflimit.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Datei und Umfang am Head prüfen. Fehlende Auswertung offenhalten.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-candidateevaluationcompleted"></a>

### CandidateEvaluationCompleted

**Ereignis · Externe Prüfung** · Operator und Prüfer

Die passive Bewertung des eingereichten Kandidaten ist abgeschlossen.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Ergebnis am genannten Stand lesen. Eine Befugnis zum Ändern oder Mergen entsteht dadurch nicht.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:162 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-candidateevaluationfailed"></a>

### CandidateEvaluationFailed

**Ereignis · Externe Prüfung** · Operator und Prüfer

Die passive Bewertung des eingereichten Kandidaten endete negativ.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Fehlgeschlagene Pflichtprüfung oder fehlenden Nachweis am Kandidaten prüfen.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:169 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-candidatesubmissionrejected"></a>

### CandidateSubmissionRejected

**Ereignis · Externe Prüfung** · Operator und Prüfer

Die Einreichung konnte dem autorisierten Prüfgegenstand nicht zuverlässig zugeordnet werden.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Einreichung, genehmigten Plan sowie Basis und Kandidaten auf Übereinstimmung prüfen.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:176 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-candidateverificationpending"></a>

### CandidateVerificationPending

**Ereignis · Externe Prüfung** · Operator und Prüfer

Ein externer Prüfnachweis für den eingereichten Kandidaten steht aus.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Auf den beauftragten Prüfer warten und dessen Lauf für die betreffende Revision kontrollieren.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:155` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-checkpointsaved"></a>

### CheckpointSaved

**Ereignis · Wiederanlauf** · Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet das Speichern eines Wiederanlaufpunkts.

- **Einordnung** · Ein gespeicherter Zwischenstand braucht eine eindeutige Bindung an den Versuch.
- **Nächster Schritt** · Bei einer Unterbrechung zuerst `samuel resume list --json` und `samuel resume inspect CHECKPOINT_KEY --json` lesen.
- **Erfolgskontrolle** · Den gefundenen Schlüssel, den offenen Schritt, die Arbeitskopie und den externen Stand vergleichen.
- **Beispiel** · Ein vorhandener Zwischenstand kann weiterhin eine menschliche Abnahme erfordern.

Quelle `samuel/core/events.py:597 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-clarificationaccepted"></a>

### ClarificationAccepted

**Ereignis · Planung** · Planverantwortliche Person

Die Antwort auf die Klärungsfrage wurde angenommen.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Den weiteren Verlauf der Planung verfolgen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:61` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-clarificationrequested"></a>

### ClarificationRequested

**Ereignis · Planung** · Planverantwortliche Person

Die Planung verlangt eine inhaltliche Klärung.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Die konkrete Frage im Issue beantworten und den angegebenen Bedienweg verwenden.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:51` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-clarificationsuperseded"></a>

### ClarificationSuperseded

**Ereignis · Planung** · Planverantwortliche Person

Eine frühere Klärung wurde durch einen neueren Stand abgelöst.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Mit der aktuellen Frage bzw. dem aktuellen Plan weiterarbeiten.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:66` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-clarificationwaiting"></a>

### ClarificationWaiting

**Ereignis · Planung** · Planverantwortliche Person

Der Versuch wartet auf die angeforderte Klärung.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Die offene Frage und ihre Zuordnung zum aktuellen Versuch prüfen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:56` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-codegenerated"></a>

### CodeGenerated

**Ereignis · Umsetzung** · Operator und Entwickler

Die Implementierung hat einen Änderungskandidaten erzeugt.

- **Einordnung** · Der Worker arbeitet im freigegebenen Änderungsumfang.
- **Nächster Schritt** · Den weiteren Prüfverlauf für genau diesen Kandidaten verfolgen.
- **Erfolgskontrolle** · Branch und Commit im SCM mit erlaubtem und tatsächlichem Diff vergleichen.
- **Beispiel** · Ein vorhandener Commit kann auch zu einem abgebrochenen Versuch gehören.

Quelle `samuel/core/events.py:117` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-commanddeduplicated"></a>

### CommandDeduplicated

**Ereignis · Betrieb** · Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet das Erkennen eines bereits bekannten Befehls.

- **Einordnung** · Die Middleware prüft den Schlüssel vor der Weitergabe. Sie kann den Aufruf auslassen und `Deduplicated` protokollieren, ohne diesen Ereignistyp zu senden.
- **Nächster Schritt** · Den ursprünglichen Auftrag verfolgen und den tatsächlichen Zustand am Ziel lesen.
- **Erfolgskontrolle** · Erst eine Bestätigung am passenden Objekt belegt die beabsichtigte Wirkung.
- **Beispiel** · Bei wiederholter Zustellung kann der zweite Aufruf entfallen, obwohl eine externe Rückmeldung zum ersten noch aussteht.

Quelle `samuel/core/events.py:562 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-configchanged"></a>

### ConfigChanged

**Ereignis · Einrichtung** · Administrator

Eine Änderung der Betriebskonfiguration wurde festgehalten.

- **Einordnung** · Eine Einstellung oder Startvoraussetzung wird geprüft.
- **Nächster Schritt** · Bei Bedarf Einstellung, Akteur und wirksamen Zeitpunkt mit dem Lauf vergleichen.
- **Erfolgskontrolle** · Wirksame Werte und Betriebsbereitschaft nach dem vorgesehenen Start kontrollieren.
- **Beispiel** · Erfolgreiches Speichern kann vor dem Betriebsstart liegen.

Quelle `samuel/core/events.py:551` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-configreloaded"></a>

### ConfigReloaded

**Ereignis · Einrichtung** · Administrator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet ein erneutes Laden der Konfiguration.

- **Einordnung** · Eine Einstellung oder Startvoraussetzung wird geprüft.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei einem unerwarteten Ergebnis die wirksame Konfiguration und den Zeitpunkt prüfen.
- **Erfolgskontrolle** · Wirksame Werte und Betriebsbereitschaft nach dem vorgesehenen Start kontrollieren.
- **Beispiel** · Erfolgreiches Speichern kann vor dem Betriebsstart liegen.

Quelle `samuel/core/events.py:505 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-configvalidationfailed"></a>

### ConfigValidationFailed

**Ereignis · Einrichtung** · Administrator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet eine fehlgeschlagene Konfigurationsprüfung.

- **Einordnung** · Eine Einstellung oder Startvoraussetzung wird geprüft.
- **Nächster Schritt** · Die bezeichnete Datei, Option und den zulässigen Wert prüfen.
- **Erfolgskontrolle** · Wirksame Werte und Betriebsbereitschaft nach dem vorgesehenen Start kontrollieren.
- **Beispiel** · Erfolgreiches Speichern kann vor dem Betriebsstart liegen.

Quelle `samuel/core/events.py:694 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-d"></a>

## D

<a id="meldung-der-betriebsstart-ist-vor-der-registrierung-fehlgeschlagen"></a>

### Der Betriebsstart ist vor der Registrierung fehlgeschlagen.

**Einrichtung · Fehler** · Admin

Der vorherige Start ist vor der Registrierung abgebrochen. Die Daten lassen sich in diesem Fall zur erneuten Übergabe prüfen.

- **Einordnung** · Eine Fehlerinformation für diesen Installationsversuch liegt vor.
- **Nächster Schritt** · Grund im Formular und Hostprotokoll lesen, Ursache beseitigen, gespeicherte Werte prüfen und Prüfen und starten erneut wählen.
- **Erfolgskontrolle** · Das Projekt ist registriert und die Dienstprüfung erfolgreich.
- **Beispiel** · Der benötigte Port war im ersten Versuch belegt.

Suchvarianten · erneut übergeben Startfehler Registrierung

Quelle `samuel/server.py` · [Anleitung – Projekt anbinden und Betrieb starten](../getting-started/setup.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-der-betriebsstart-läuft-im-hintergrund-du-kannst-dieses-terminal-schließen"></a>

### Der Betriebsstart läuft im Hintergrund. Du kannst dieses Terminal schließen.

**Installer · Übergabe** · Admin am Dockerhost

Der Host hat die weitere Bearbeitung übernommen. Der Betriebsstart des Dienstes kann noch ausstehen.

- **Einordnung** · Der Hintergrundprozess hat Bereitschaft gemeldet.
- **Nächster Schritt** · Ab dieser Bestätigung darfst du das Fenster schließen. Öffne das Dashboard und bestätige im Tab Einrichtung die eingetragenen Werte. Bewahre den angezeigten Protokollpfad auf.
- **Erfolgskontrolle** · Einrichtung abgeschlossen und Status → Betrieb bereit.
- **Beispiel** · Die SSH-Sitzung endet, der Browser bleibt für die Einrichtung nutzbar.

Suchvarianten · SSH Terminal Konsole schließen Strg+C Übergabe

Quelle `tools/github_bootstrap.py` · [Anleitung – Installation und Erstanmeldung](../getting-started/install.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-diagnosticraised"></a>

### DiagnosticRaised

**Ereignis · Betrieb** · Operator

Eine strukturierte Diagnose liegt vor. Sie kann aus einer Warnung, einer Fehlermeldung oder der Behandlung eines fehlgeschlagenen Befehls stammen.

- **Einordnung** · Eine interne Beobachtung betrifft den Verarbeitungspfad.
- **Nächster Schritt** · Kategorie, Schweregrad, Quelle und konkreten Grund im Eintrag lesen.
- **Erfolgskontrolle** · Die tatsächlich erreichte Folgestufe am selben Vorgang prüfen.
- **Beispiel** · Ein technischer Rückgabewert lässt das fachliche Ergebnis offen.

Quelle `samuel/core/events.py:510` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-diff-secret-scan"></a>

### diff_secret_scan

**Prüfung** · Prüfer und Operator

Die Prüfung auf vertrauliche Werte meldet einen Befund.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Betroffenen Stand geschützt prüfen. Keine Rohwerte veröffentlichen und die Nachprüfung abwarten.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-durable-approval-valid"></a>

### durable_approval_valid

**Freigabediagnose** · Planverantwortliche Person

Eine dauerhafte menschliche Freigabe für den konkreten Plan wurde verifiziert.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Keine erneute Freigabe nötig. Falls der Auftrag steht, die spätere Workflowphase und deren eigenen Grund öffnen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/approval_diagnostics.py` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-e"></a>

## E

<a id="meldung-eine-übergabe-ist-bereits-aktiv"></a>

### Eine Übergabe ist bereits aktiv.

**Installer · Warten** · Admin am Dockerhost

Eine parallele Übergabe wurde abgelehnt.

- **Einordnung** · Die Sperre für den Hostvorgang konnte nicht übernommen werden.
- **Nächster Schritt** · Ersten Vorgang und Protokoll prüfen. Keinen weiteren Start parallel auslösen.
- **Erfolgskontrolle** · Der ursprüngliche Vorgang endet oder meldet den Grund des Abbruchs.
- **Beispiel** · Der Startbefehl wurde zweimal ausgeführt.

Suchvarianten · zweiter Start gesperrt parallel

Quelle `tools/samuel-container` · [Anleitung – Installation und Erstanmeldung](../getting-started/install.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-einrichtung-abgeschlossen-du-kannst-als-admin-weiterarbeiten-oder-das-konto-wechseln"></a>

### Einrichtung abgeschlossen. Du kannst als Admin weiterarbeiten oder das Konto wechseln.

**Einrichtung · Erfolg** · Admin

Der gelesene Betriebsstatus lautet ready.

- **Einordnung** · Technische Prüfung, Projektbereitschaft und aktueller Prüfbericht passen zusammen.
- **Nächster Schritt** · Keine Aktion nötig. Für die tägliche Arbeit kann ein eingeschränktes Konto genutzt werden.
- **Erfolgskontrolle** · Status → Betrieb zeigt Bereit.
- **Beispiel** · Ein einzelnes Admin-Konto reicht für den ersten Start.

Suchvarianten · fertig produktiv angemeldet Operator optional

Quelle `samuel/server.py` · [Anleitung – Projekt anbinden und Betrieb starten](../getting-started/setup.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-einstellungen-gespeichert-der-dockerhost-prüft-das-projekt-und-startet-den-betrieb-im-hintergrund"></a>

### Einstellungen gespeichert. Der Dockerhost prüft das Projekt und startet den Betrieb im Hintergrund.

**Einrichtung · Warten** · Admin

Die Eingaben sind angenommen. Der Host bereitet das Projekt und den Dienst vor.

- **Einordnung** · Die Übergabe wurde ausgelöst.
- **Nächster Schritt** · Keine Aktion nötig, solange der Start voranschreitet. Bei längerem Stillstand den Status erneut lesen und das Hostprotokoll prüfen.
- **Erfolgskontrolle** · Der Betriebsstatus wird bereit oder zeigt eine konkrete Ursache.
- **Beispiel** · Die Arbeitskopie wird erstmals bereitgestellt.

Suchvarianten · Übernahme läuft Wartezeit Hoststart

Quelle `samuel/server.py` · [Anleitung – Projekt anbinden und Betrieb starten](../getting-started/setup.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-error"></a>

### error

**Kriterienstatus** · Prüfer und Operator

Die Auswertung selbst ist auf einen Fehler gestoßen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Fehlergrund der Einzelprüfung lesen. Bei TEST beispielsweise fehlenden Runner, ungültigen Selektor oder Zeitüberschreitung unterscheiden.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-evalcompleted"></a>

### EvalCompleted

**Ereignis · Prüfung** · Prüfer und Operator

Eine Evaluation ist abgeschlossen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Die Entscheidung und Einzelbefunde dieser Evaluation lesen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:449` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-evalfailed"></a>

### EvalFailed

**Ereignis · Prüfung** · Prüfer und Operator

Eine Evaluation meldet einen Fehler oder eine negative Entscheidung.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Den ausgegebenen Grund und die zugrunde liegenden Kriterien prüfen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:454` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-evaluationsubjectinvalidated"></a>

### EvaluationSubjectInvalidated

**Ereignis · Prüfung** · Prüfer und Operator

Der aktuelle PR-Stand passt nicht mehr zum zuvor geprüften Stand.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Head und Basis abgleichen und den aktuellen Stand auf dem vorgesehenen Weg prüfen lassen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:263` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-f"></a>

## F

<a id="meldung-failed"></a>

### failed

**Kriterienstatus** · Prüfer und Operator

Die Prüfung eines Kriteriums ergab keinen Erfolg. Bei TEST kann bereits das Laden des Tests scheitern.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Den Einzelbefund öffnen. Bei TEST zwischen fehlendem Werkzeug, Ladefehler und fehlgeschlagener Assertion unterscheiden.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-g"></a>

## G

<a id="meldung-gateevaluationcompleted"></a>

### GateEvaluationCompleted

**Ereignis · Prüfung** · Prüfer und Operator

Die Gate-Auswertung liegt vor. Ein gesperrter Stand kann dieses Ereignis ebenfalls auslösen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Bei Stillstand das Feld blocked und das erste fehlgeschlagene Pflichtgate für denselben Kandidaten lesen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · blocked=true bei G-11 FAILED. Die Auswertung ist abgeschlossen, der Weg gesperrt.

Suchvarianten · Gate blockiert blocked

Quelle `samuel/core/events.py:141` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-gateevaluationunavailable"></a>

### GateEvaluationUnavailable

**Ereignis · Prüfung** · Prüfer und Operator

Die Prüfung konnte keine vollständige Auswertung für diesen Stand bereitstellen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Ursache der fehlenden Auswertung und Identität des Kandidaten prüfen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:148` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-gatefailed"></a>

### GateFailed

**Ereignis · Prüfung** · Prüfer und Operator

Ein Gate meldet eine Abweichung. Pflichtstatus, Gate und Einzelbefund gemeinsam lesen.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Gate-ID, Pflichtstatus und konkreten Grund am geprüften Kandidaten öffnen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Suchvarianten · GateFailedEvent

Quelle `samuel/core/events.py:439` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-gatespassed"></a>

### GatesPassed

**Ereignis · Prüfung** · Prüfer und Operator

Die Gate-Auswertung für den geprüften Stand lässt die PR-Anlage zu. Ob ein PR angelegt wurde, muss gesondert bestätigt werden.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Den nachfolgenden PR sowie die dort erforderlichen CI- und Review-Ergebnisse prüfen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:132` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-h"></a>

## H

<a id="meldung-healingaborted"></a>

### HealingAborted

**Ereignis · Wiederanlauf** · Operator

Die automatische Reparatur wurde beendet.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Den Abschlussgrund und die für den verbleibenden Zustand angebotene Aktion prüfen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:677` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-healingattemptcompleted"></a>

### HealingAttemptCompleted

**Ereignis · Wiederanlauf** · Operator

Die Reparaturrunde hat ein Ergebnis geliefert.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Status, geänderten Kandidaten und erneute Prüfergebnisse ansehen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:668` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-healingattemptstarted"></a>

### HealingAttemptStarted

**Ereignis · Wiederanlauf** · Operator

Ein automatischer Reparaturversuch ist angelaufen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Sein Ergebnis für denselben Versuch abwarten.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:660` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-healingclassified"></a>

### HealingClassified

**Ereignis · Wiederanlauf** · Operator

S.A.M.U.E.L. hat entschieden, ob der vorliegende Gatebefund für automatische Reparatur geeignet ist.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Die Einstufung und den Grund prüfen. Bei offener menschlicher Abnahme den konkreten Status beachten.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:644` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-healingfailed"></a>

### HealingFailed

**Ereignis · Wiederanlauf** · Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet eine fehlgeschlagene automatische Reparatur.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Den ursprünglichen Befund und die konkrete Ursache des Reparaturfehlers lesen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:639 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-healingsuggested"></a>

### HealingSuggested

**Ereignis · Wiederanlauf** · Operator

Das Modell hat eine mögliche Korrektur vorgeschlagen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Die nachfolgende Umsetzung und deren Prüfergebnisse verfolgen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:651` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-hintergrundstart-nicht-bestätigt"></a>

### Hintergrundstart nicht bestätigt.

**Installer · Fehler** · Admin am Dockerhost

Der Installer hat keine rechtzeitige Übernahmebestätigung erhalten. Der tatsächliche Zustand muss geprüft werden.

- **Einordnung** · Das erwartete Bereitschaftssignal ist innerhalb der Wartezeit ausgeblieben.
- **Nächster Schritt** · Lies das Installationsprotokoll über den angezeigten Befehl und prüfe laufende Vorgänge. Nach Klärung denselben Installationsbefehl verwenden.
- **Erfolgskontrolle** · Die Bestätigung der Übergabe erscheint.
- **Beispiel** · Der vorbereitete Dienst startet zu spät.

Suchvarianten · Warten Terminal nicht beenden keine Bestätigung

Quelle `tools/samuel-container` · [Anleitung – Installation und Erstanmeldung](../getting-started/install.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-hookintegrityfailed"></a>

### HookIntegrityFailed

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet eine fehlgeschlagene Integritätsprüfung eines Hooks.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Betroffenen Hook und die erwartete Integritätsvorgabe mit dem bereitgestellten Stand abgleichen.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:729 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-i"></a>

## I

<a id="meldung-implementationfailed"></a>

### ImplementationFailed

**Ereignis · Umsetzung** · Operator und Entwickler

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet einen Fehler bei der Umsetzung.

- **Einordnung** · Der Worker arbeitet im freigegebenen Änderungsumfang.
- **Nächster Schritt** · Den ersten konkreten Implementierungsfehler und die Bindung an den freigegebenen Plan lesen.
- **Erfolgskontrolle** · Branch und Commit im SCM mit erlaubtem und tatsächlichem Diff vergleichen.
- **Beispiel** · Ein vorhandener Commit kann auch zu einem abgebrochenen Versuch gehören.

Quelle `samuel/core/events.py:689 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-inline-attribution"></a>

### inline_attribution

**Planungskontext** · Operator

Der Kontextabschnitt erklärt dem Modell, ob der Dienst bei unterstützten Dateitypen technische Kommentare mit llm: ergänzen kann. Der Abschnitt kann auch bei ausgeschaltetem Funktionsschalter vorhanden sein.

- **Einordnung** · Eine interne Beobachtung betrifft den Verarbeitungspfad.
- **Nächster Schritt** · Normalerweise keine Aktion. Bei exakt vorgegebenem Dateiinhalt einen möglichen Konflikt vor der Freigabe klären. Der Schalter im Betrieb heißt llm_attribution.
- **Erfolgskontrolle** · Die tatsächlich erreichte Folgestufe am selben Vorgang prüfen.
- **Beispiel** · Ein technischer Rückgabewert lässt das fachliche Ergebnis offen.

Quelle `samuel/slices/planning/handler.py` · [Anleitung – Funktionsschalter verstehen und prüfen](../operations/feature-flags.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-integrityviolation"></a>

### IntegrityViolation

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

Eine Integritätsprüfung hat abweichende Werte gefunden.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Betroffenes Artefakt sowie erwarteten und beobachteten Wert prüfen.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:542` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-issueclosed"></a>

### IssueClosed

**Ereignis · Auftrag** · Operator

Das SCM meldet, dass ein Issue geschlossen wurde.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Bei unerwartetem Abschluss Akteur und Begründung im Issue prüfen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:315 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-issuecommented"></a>

### IssueCommented

**Ereignis · Auftrag** · Operator

Ein neuer Issue-Kommentar wurde als SCM-Aktivität beobachtet.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Bei Bedarf den Originalkommentar und seinen Autor lesen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:320 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-issueopened"></a>

### IssueOpened

**Ereignis · Auftrag** · Operator

Das SCM meldet, dass ein Issue geöffnet wurde.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Reine Aktivitätsmeldung. Bei Bedarf Akteur und Issue im SCM öffnen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:310 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-issueready"></a>

### IssueReady

**Ereignis · Auftrag** · Operator

Das Issue wurde zur Bearbeitung gemeldet. Die erfolgreiche Übernahme ist separat zu prüfen.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Bei regulärem Fortschritt ist nichts zu tun. Fehlt der Plan, den anschließenden Planungsversuch im Issue ansehen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:31` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-issueskipped"></a>

### IssueSkipped

**Ereignis · Auftrag** · Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet ein übersprungenes Issue.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Den konkreten Auswahlgrund, Einstieg und aktuellen Issue-Status prüfen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Im betreffenden Scan wurde keine Arbeit für das Issue aufgenommen.

Quelle `samuel/core/events.py:724 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-l"></a>

## L

<a id="meldung-live-status-des-ci-runners-mit-diesem-zugang-nicht-prüfbar"></a>

### Live-Status des CI-Runners mit diesem Zugang nicht prüfbar.

**Diagnose · Hinweis** · Repositoryverwaltung

Die Erreichbarkeit des Runners ist mit diesem Zugriff nicht belegt. Ein früherer Job und der aktuelle Runnerstatus sind verschiedene Informationen.

- **Einordnung** · Die Liveabfrage war mit dem vorhandenen Zugriff nicht aussagekräftig.
- **Nächster Schritt** · Unter Einstellungen → Actions → Runner im Zielrepository Online-Status und Label mit dem Workflow vergleichen.
- **Erfolgskontrolle** · Der erforderliche Job läuft für die erwartete Revision mit dem passenden Label.
- **Beispiel** · Ein bestandener PR-Job kann neben diesem Hinweis stehen.

Suchvarianten · Actions Runner online Label Pflichtjob

Quelle `samuel/adapters/actions_readiness.py` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llm-attribution"></a>

### llm_attribution

**Funktionsschalter** · Operator

Dieser Schalter steuert die technischen Attributionskommentare in unterstützten Dateien. Bei HTML und CSS fügt diese Funktion keinen Inline-Marker ein.

- **Einordnung** · Dateiendung und wirksame Konfiguration bestimmen, ob die Funktion einen Kommentar ergänzen kann.
- **Nächster Schritt** · Bei Bedarf den Schalter in der Compliance-Ansicht und die Dateiendung prüfen. Vor einer Änderung die Vorgaben der gewählten Risikoklasse beachten.
- **Erfolgskontrolle** · Den tatsächlichen Diff lesen. Zusätzlich die Zuordnung im Commit prüfen.
- **Beispiel** · Auch bei aktiviertem Schalter kann eine CSS-Datei ohne technischen Kommentar bleiben.

Quelle `samuel/core/attribution.py` · [Anleitung – Voreinstellungen der Funktionsschalter](feature-defaults.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llm-provider-unavailable"></a>

### llm_provider_unavailable

**Modell** · Operator

Ein Modellaufruf scheiterte. Bei HTTP 402 zuerst Abrechnung und Ausgabenlimit prüfen.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Aufgabe und Zeitfenster prüfen. Für einen Wechsel den gescheiterten Versuch geordnet beenden, Route im Leerlauf korrigieren und ausdrücklich neu planen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `docs/DASHBOARD.md` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#modell) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llmbudgetattemptreserved"></a>

### LLMBudgetAttemptReserved

**Ereignis · Modell** · Operator

Für einen Modellaufruf wurde Budget reserviert.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei regulärem Verlauf die spätere Abrechnung abwarten.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:490` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llmbudgetattemptsettled"></a>

### LLMBudgetAttemptSettled

**Ereignis · Modell** · Operator

Die Abrechnung eines reservierten Modellaufrufs wurde erfasst.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei Fragen zum Verbrauch Reservierung und Abrechnung desselben Versuchs vergleichen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:495` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llmbudgetblocked"></a>

### LLMBudgetBlocked

**Ereignis · Modell** · Operator

Die lokale Budgetverwaltung hat den Vorgang vor dem Aufruf oder beim Verbuchen angehalten. Die Phase entscheidet, ob bereits ein Aufruf stattgefunden haben kann.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Das betroffene Limit, bereits gebundenes Budget und die zulässige Bedienhandlung prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:500` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llmcallcompleted"></a>

### LLMCallCompleted

**Ereignis · Modell** · Operator

Ein Modellaufruf wurde als abgeschlossen erfasst.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Für die fachliche Entscheidung das Ergebnis des zugehörigen Workflow-Schritts ansehen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:602` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-llmunavailable"></a>

### LLMUnavailable

**Ereignis · Modell** · Operator

Der benötigte Modellzugang ist für die Aufgabe nicht verfügbar.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Für die betroffene Route Verfügbarkeit und Konfiguration prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:472` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-lockfilechanged"></a>

### LockfileChanged

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

Eine Änderung im Lockfile verändert den festgeschriebenen Abhängigkeitssatz.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Im PR angegebene hinzugefügte und entfernte Pakete mit dem Auftrag vergleichen.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:607` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-m"></a>

## M

<a id="meldung-manual-pending"></a>

### manual_pending

**Kriterienstatus** · Prüfer und Operator

Für das manuelle Kriterium fehlt eine gültige Bestätigung am geprüften Stand.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Gegenstand am richtigen Kandidaten fachlich prüfen. Nur bei Erfolg die angebotene gebundene Bestätigung verwenden.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-mergeoutcomeunknown"></a>

### MergeOutcomeUnknown

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Es ist unklar, ob der angeforderte Merge im SCM wirksam wurde.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Zuerst PR-Status und Zielbranch im SCM lesen. Eine zweite Merge-Anforderung vor Klärung kann die Diagnose erschweren.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:293` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-missing-evidence"></a>

### missing_evidence

**Kriterienstatus** · Prüfer und Operator

Der geforderte Nachweis fehlt oder passt nicht zum Prüfgegenstand.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Kriterien-ID, Kandidat, Basis und Nachweisquelle vergleichen. Den angezeigten fehlenden Nachweis herstellen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Eine Änderung vom Ergebnis bis zum Auftrag prüfen](../assurance/evidence.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-n"></a>

## N

<a id="meldung-no-parseable-patches"></a>

### no_parseable_patches

**Auftrag** · Operator

Es liegt keine anwendbare Änderung aus der Modellantwort vor.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Antwortgrenze, Kontext und zulässige Pfade prüfen. Einen Commit nur nach Sichtung bestätigen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-not-applicable"></a>

### not_applicable

**Kriterienstatus** · Prüfer und Operator

Der Prüfschritt meldet, dass das Kriterium im betrachteten Kontext nicht anwendbar ist.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Die Begründung und die Regel für dieses Kriterium prüfen. Ein Pflichtnachweis kann dadurch weiterhin ausstehen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-o"></a>

## O

<a id="meldung-outofscopediff"></a>

### OutOfScopeDiff

**Ereignis · Umsetzung** · Operator und Entwickler

Der tatsächliche Diff berührt Pfade außerhalb des erwarteten Planumfangs.

- **Einordnung** · Der Worker arbeitet im freigegebenen Änderungsumfang.
- **Nächster Schritt** · Diff mit freigegebenem Plan vergleichen und den verbindlichen Scope-Gatebefund lesen.
- **Erfolgskontrolle** · Branch und Commit im SCM mit erlaubtem und tatsächlichem Diff vergleichen.
- **Beispiel** · Ein vorhandener Commit kann auch zu einem abgebrochenen Versuch gehören.

Quelle `samuel/core/events.py:421` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-p"></a>

## P

<a id="meldung-passed"></a>

### passed

**Kriterienstatus** · Prüfer und Operator

Ein einzelnes Akzeptanzkriterium ist beim geprüften Stand erfüllt.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Keine Aktion für dieses Kriterium. Für den Gesamtstand die übrigen Pflichtkriterien prüfen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/acceptance.py` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plan-approval-authority-missing"></a>

### plan_approval_authority_missing

**Freigabediagnose** · Planverantwortliche Person

Für die aktuelle Planfassung fehlt eine gültige dauerhafte Freigabe. Ein sichtbares Label kann trotzdem vorhanden sein.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Aktuellen Plan und status:plan prüfen. Fehlt die gültige Bindung, den im Dashboard angebotenen Freigabeweg für diese Fassung verwenden. Bei Labelbetrieb muss der Dienst die neue menschliche Aktion verarbeiten.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/approval_diagnostics.py` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plan-prerequisite-missing"></a>

### plan_prerequisite_missing

**Auftrag** · Operator

Eine Voraussetzung für die Planung fehlt.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Den Detailbefund im Issue lesen und Zugang, Eingabe oder Pflichtnachweis klären.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plan-verification-method-unavailable"></a>

### plan_verification_method_unavailable

**Auftrag** · Operator

Der verlangte Projektprüfweg ist nicht verfügbar.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Für TEST oder IMPORT den geeigneten lokalen oder qualifizierten externen Weg bereitstellen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plan-verification-policy-changed"></a>

### plan_verification_policy_changed

**Auftrag** · Operator

Die Prüfmethode weicht von der Planbindung ab.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Prüfkonfiguration vergleichen und nach Klärung neu planen und freigeben.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planapproved"></a>

### PlanApproved

**Ereignis · Planung** · Planverantwortliche Person

Das Workflow-Ereignis für die Planfreigabe liegt vor.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Im Dashboard die dauerhafte Freigabe für genau den Plan und den anschließenden Umsetzungsschritt prüfen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Das Label ist sichtbar. Unter Menschliche Planfreigabe muss die neue Fassung angenommen sein.

Quelle `samuel/core/events.py:90` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planblocked"></a>

### PlanBlocked

**Ereignis · Planung** · Planverantwortliche Person

Eine Planprüfung hat den Entwurf gestoppt.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Den Grund im Planbefund lesen und die dort verlangte Klärung oder Korrektur vornehmen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:46` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plancomplexitywarn"></a>

### PlanComplexityWarn

**Ereignis · Planung** · Planverantwortliche Person

Der Umfang des Plans hat einen Hinweis oder eine Teilungsempfehlung ausgelöst.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Vor der Freigabe prüfen, ob der Plan als Ganzes umsetzbar ist. Eine Warnung allein beendet keinen Versuch.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:430` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plancontextloaded"></a>

### PlanContextLoaded

**Ereignis · Planung** · Planverantwortliche Person

Der Planer hat Projektkontext für den Auftrag geladen.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei einem fachlich falschen Plan prüfen, welche Dateien und Kontextteile einbezogen wurden.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:345` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-plancreated"></a>

### PlanCreated

**Ereignis · Planung** · Planverantwortliche Person

Der Planer hat einen Entwurf erzeugt.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Auf Prüfung und Veröffentlichung warten. Die menschliche Freigabe gehört zum danach veröffentlichten Plan.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:36` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planfeedbackreceived"></a>

### PlanFeedbackReceived

**Ereignis · Planung** · Planverantwortliche Person

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet den Eingang einer Rückmeldung zum Plan.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Prüfen, auf welche Planfassung sich die Rückmeldung bezieht.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:95 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planning-fehlgeschlagen-http-402"></a>

### planning fehlgeschlagen (HTTP 402)

**Modell** · Operator

Ein Modellaufruf scheiterte. Bei HTTP 402 zuerst Abrechnung und Ausgabenlimit prüfen.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Aufgabe und Zeitfenster prüfen. Für einen Wechsel den gescheiterten Versuch geordnet beenden, Route im Leerlauf korrigieren und ausdrücklich neu planen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `docs/DASHBOARD.md` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#modell) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planning-retry-fehlgeschlagen-http-402"></a>

### planning_retry fehlgeschlagen (HTTP 402)

**Modell** · Operator

Ein Modellaufruf scheiterte. Bei HTTP 402 zuerst Abrechnung und Ausgabenlimit prüfen.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Aufgabe und Zeitfenster prüfen. Für einen Wechsel den gescheiterten Versuch geordnet beenden, Route im Leerlauf korrigieren und ausdrücklich neu planen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `docs/DASHBOARD.md` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md#modell) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planposted"></a>

### PlanPosted

**Ereignis · Planung** · Planverantwortliche Person

Der Plan ist als Kommentar im Issue verfügbar.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Umfang, Kriterien und Prüfbarkeit durchsehen. Den aktuellen Plan nur bei Zustimmung freigeben.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Der Plan steht im Issue. Die Freigabe steht noch aus.

Quelle `samuel/core/events.py:71` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planprecheckcompleted"></a>

### PlanPreCheckCompleted

**Ereignis · Planung** · Planverantwortliche Person

Die Vorprüfung des Entwurfs ist abgeschlossen.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Einzelbefunde, Warnungen und die anschließende Entscheidung des Planers lesen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:379` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planreplanrejected"></a>

### PlanReplanRejected

**Ereignis · Planung** · Planverantwortliche Person

Die angeforderte Planung wurde zurückgewiesen. Ein aktiver Plan kann einen neuen normalen Planungsstart sperren.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Den aktiven Plan und den angegebenen Grund prüfen. Soll der Plan ersetzt werden, den ausdrücklichen Replan mit Begründung verwenden.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:76` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planretry"></a>

### PlanRetry

**Ereignis · Planung** · Planverantwortliche Person

Der Planer startet einen Korrekturversuch für einen beanstandeten Entwurf.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Kein zusätzlicher Start erforderlich. Anschließend die Entscheidung über den korrigierten Entwurf prüfen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:100` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planretryevaluated"></a>

### PlanRetryEvaluated

**Ereignis · Planung** · Planverantwortliche Person

Die Korrektur am Plan wurde bewertet.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Den ausgewählten Plan bzw. die dokumentierten Ablehnungsgründe ansehen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:105` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planrevised"></a>

### PlanRevised

**Ereignis · Planung** · Planverantwortliche Person

Eine überarbeitete Planfassung wurde gemeldet.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Für die Freigabe die aktuelle Fassung öffnen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:112` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planrevoked"></a>

### PlanRevoked

**Ereignis · Planung** · Planverantwortliche Person

Die bisherige konkrete Planfassung wurde widerrufen.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Auf den Ersatzplan achten. Die neue Fassung braucht eine eigene menschliche Freigabe.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:83` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-planvalidated"></a>

### PlanValidated

**Ereignis · Planung** · Planverantwortliche Person

Die Planprüfung hat ihr Ergebnis protokolliert.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Prüfergebnis sowie den tatsächlich veröffentlichten Plan lesen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:41` · [Anleitung – Plan freigeben und fachliche Kriterien abnehmen](../workflows/plan-approval.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-prcreated"></a>

### PRCreated

**Ereignis · Review und SCM** · PR-Verantwortliche Person

S.A.M.U.E.L. hat einen Pull Request gemeldet.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Den verknüpften PR, dessen Head, Review und CI-Ergebnis prüfen.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:246` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-prcreationfailed"></a>

### PRCreationFailed

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Nach der Gateprüfung konnte der Dienst keinen gültigen PR bestätigen.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · SCM-Antwort, Berechtigung und bereits vorhandenen PR prüfen, bevor eine weitere Erstellung versucht wird.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:251` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-precommitcheckcompleted"></a>

### PreCommitCheckCompleted

**Ereignis · Prüfung** · Prüfer und Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet den Abschluss einer Prüfung vor einem Commit.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Das tatsächliche Einzelergebnis und den geprüften Stand ansehen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:582 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-prmerged"></a>

### PRMerged

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Der Dienst hat eine Übernahme des geprüften Stands bestätigt. Sie kann von außen angestoßen worden sein.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Quelle und Merge-Absicht getrennt prüfen. native_merge_confirmed dokumentiert eine Beobachtung. Das Ereignis allein belegt den ausführenden Account nicht.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · native_merge_confirmed zeigt die Beobachtung einer Übernahme. Den ausführenden Account im SCM prüfen.

Suchvarianten · Merge übernommen gemergt native_merge_confirmed expected_head_merge_confirmed

Quelle `samuel/core/events.py:270` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-projekt-noch-nicht-geprüft"></a>

### Projekt noch nicht geprüft.

**Einrichtung · Diagnose** · Admin

Im gelesenen Stand fehlt ein aktueller Bericht. In dieser Vorabversion kann auch ein fehlgeschlagener Abruf so erscheinen.

- **Einordnung** · Der Bericht fehlt oder die Einrichtung hat den Betriebsstatus nicht erhalten.
- **Nächster Schritt** · Zuerst den Status erneut lesen und unter Diagnose die letzte Prüfzeit prüfen. Nur bei tatsächlich ausstehender Prüfung eine neue Modellabfrage auslösen. Sie kann Kosten verursachen.
- **Erfolgskontrolle** · Aktueller Prüfzeitpunkt und Dienststatus sind lesbar.
- **Beispiel** · Bei einem vorübergehenden HTTP 503 zuerst erneut lesen.

Suchvarianten · Dienstprüfung offen Statusabruf 503 fehlt

Quelle `samuel/server.py` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-prompt-binding-mismatch"></a>

### prompt_binding_mismatch

**Auftrag** · Operator

Der Promptstand weicht von der Laufbindung ab.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Freigegebenen Stand wiederherstellen oder den Versuch geordnet beenden und mit gültiger Bindung neu planen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-promptinjectionriskdetected"></a>

### PromptInjectionRiskDetected

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

Im ungeprüften Eingabetext wurde ein auffälliges Anweisungsmuster erkannt.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Bedeutung des beanstandeten Texts prüfen und beurteilen, ob er zum Auftrag gehört.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:398` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providercircuitopen"></a>

### ProviderCircuitOpen

**Ereignis · Modell** · Operator

Der Dienst setzt weitere Aufrufe an einen Modellanbieter vorübergehend aus.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Bei wiederholtem Auftreten die vorhergehenden Anbieterfehler und den konfigurierten Wiederanlauf prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:592` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providerfallbackused"></a>

### ProviderFallbackUsed

**Ereignis · Modell** · Operator

Der Wechsel zum nächsten Anbieter wurde angekündigt. Ob er einen Auftrag erhalten oder beantwortet hat, ist noch offen.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Den Wechselgrund sowie den nächsten Aufruf und die Antwort auf der tatsächlich genutzten Route prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:699` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providergateevaluationcompleted"></a>

### ProviderGateEvaluationCompleted

**Ereignis · Externe Prüfung** · Operator und Prüfer

Die externen Nachweise wurden gegen die Gates ausgewertet.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Einzelergebnisse und Bindung an den Kandidaten lesen.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:204` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providerverificationblocked"></a>

### ProviderVerificationBlocked

**Ereignis · Externe Prüfung** · Operator und Prüfer

Der externe Prüfweg hat die weitere Verarbeitung gesperrt.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Den ausgegebenen Einzelgrund und den externen Lauf am identischen Stand prüfen.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:197` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providerverificationpending"></a>

### ProviderVerificationPending

**Ereignis · Externe Prüfung** · Operator und Prüfer

Die Zuordnung zum externen Prüflauf oder dessen Ausführung steht aus.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Beim konfigurierten Prüfdienst nach demselben Auftrag und seiner Revision sehen.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:190` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-providerverificationrequested"></a>

### ProviderVerificationRequested

**Ereignis · Externe Prüfung** · Operator und Prüfer

Ein konkreter Auftrag an einen externen Prüfer wurde dauerhaft erfasst oder wiedergefunden.

- **Einordnung** · Eine externe Einreichung oder ein Prüfnachweis muss dem Auftrag zugeordnet werden.
- **Nächster Schritt** · Den zugehörigen Auftrag verfolgen. Eine doppelte Anforderung ist nicht nötig.
- **Erfolgskontrolle** · Erst eindeutige Bindung von Anfrage, Prüflauf, Vertrag und Head trägt das Urteil.
- **Beispiel** · Ein grüner Lauf für einen alten Head reicht nicht.

Quelle `samuel/core/events.py:183` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-pullrequestclosed"></a>

### PullRequestClosed

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Das SCM meldet einen geschlossenen Pull Request.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Im SCM prüfen, ob er gemergt oder ohne Merge geschlossen wurde.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:335 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-pullrequestmerged"></a>

### PullRequestMerged

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Das SCM meldet einen zusammengeführten Pull Request.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Bei Bedarf Akteur, Zielbranch und Merge-Commit kontrollieren.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:330 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-pullrequestopened"></a>

### PullRequestOpened

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Das SCM meldet einen geöffneten Pull Request.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Den PR für Details öffnen. Die Meldung allein beweist keine Prüfung durch S.A.M.U.E.L.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:325 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Zustände, Ereignisse und technische Verträge](state.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-q"></a>

## Q

<a id="meldung-qualitycheckcompleted"></a>

### QualityCheckCompleted

**Ereignis · Prüfung** · Prüfer und Operator

Eine Qualitätsmessung zu Modell, Anbieter und Aufgabe wurde aus einer Evaluation erfasst.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Bei einer Auswertung die Einzelkriterien und den betreffenden Lauf mitlesen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:627` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-qualityfailed"></a>

### QualityFailed

**Ereignis · Prüfung** · Prüfer und Operator

Mindestens eine Qualitätsprüfung meldete einen Fehler.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Namen der Einzelprüfung, Datei und Ausgabe des betroffenen Kandidaten lesen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:127` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-qualitypassed"></a>

### QualityPassed

**Ereignis · Prüfung** · Prüfer und Operator

Die ausgeführten Qualitätsprüfungen meldeten Erfolg.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Keine Aktion aus dieser Meldung. Die übrigen Pflichtprüfungen haben eigene Ergebnisse.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:122` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-qualityretry"></a>

### QualityRetry

**Ereignis · Prüfung** · Prüfer und Operator

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet eine erneute Qualitätsprüfung.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Das Ergebnis der zugehörigen Einzelprüfung lesen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:719 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-r"></a>

## R

<a id="meldung-ready-for-agent"></a>

### ready-for-agent

**Auftrag** · Operator

Das Issue steht zur Auswahl.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Watch-Konfiguration und tatsächliche Übernahme im Workflow kontrollieren.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-resumeattempted"></a>

### ResumeAttempted

**Ereignis · Wiederanlauf** · Operator

Eine gebundene Fortsetzung hat die Prüfung ihrer Voraussetzungen begonnen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Das folgende Ergebnis für denselben Checkpoint abwarten.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:218` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-resumeblocked"></a>

### ResumeBlocked

**Ereignis · Wiederanlauf** · Operator

Die Fortsetzung wurde am Checkpoint angehalten.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Grund, Prüfvoraussetzungen und eventuell ungeklärte externe Wirkungen im selben Versuch ansehen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:232` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-resumecompleted"></a>

### ResumeCompleted

**Ereignis · Wiederanlauf** · Operator

Der Fortsetzungsversuch ist erfolgt. Bei `pending=true` kann die externe Prüfung noch laufen.

- **Einordnung** · Ein Zwischenstand oder eine Reparatur wird bewertet.
- **Nächster Schritt** · Die Felder `pending` und `boundary`, soweit vorhanden, sowie das Folgeergebnis für diesen Zwischenstand prüfen.
- **Erfolgskontrolle** · Wirkung und Identität im SCM bestätigen, bevor eine weitere Aktion erfolgt.
- **Beispiel** · Nach Verbindungsabbruch kann ein Push bereits angekommen sein.

Quelle `samuel/core/events.py:225` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-reviewblocked"></a>

### ReviewBlocked

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Eine Review- oder Merge-Regel hat angehalten.

- **Einordnung** · Review, PR-Status und Übernahme sind getrennt zu prüfen.
- **Nächster Schritt** · Das konkrete Review-Urteil bzw. die betroffene Merge-Voraussetzung prüfen.
- **Erfolgskontrolle** · Head und bestätigten Zielstand im SCM mit der Reviewentscheidung abgleichen.
- **Beispiel** · Ein PR kann trotz abgeschlossenem Review blockiert bleiben.

Quelle `samuel/core/events.py:286` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-reviewcompleted"></a>

### ReviewCompleted

**Ereignis · Review und SCM** · PR-Verantwortliche Person

Das vollständige Review wurde für einen konkreten Prüfgegenstand validiert. Auch ein blockierendes Urteil ist möglich.

- **Einordnung** · Das Urteil liegt vor, bevor der Dienst die Rückmeldung im SCM veröffentlicht.
- **Nächster Schritt** · `decision`, Befunde und Prüfgegenstand vergleichen. Danach die Veröffentlichung und mögliche Folgeschritte am PR prüfen.
- **Erfolgskontrolle** · Für die Übernahme müssen die Entscheidung, der aktuelle Head und die erforderlichen Freigaben zusammenpassen.
- **Beispiel** · Ein blockierendes Urteil bleibt relevant, auch wenn der Kommentar scheitert und eine spätere Blockiermeldung fehlt.

Quelle `samuel/core/events.py:279` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-s"></a>

## S

<a id="meldung-scm-zustand-ist-nicht-verfügbar"></a>

### SCM-Zustand ist nicht verfügbar.

**Einrichtung · Speichern** · Admin

Der Dienst konnte den für den Wechsel nötigen Repositoryzustand nicht bestimmen.

- **Einordnung** · Eine sichere Beurteilung des laufenden Zustands fehlt. Dies belegt für sich keinen aktiven Auftrag.
- **Nächster Schritt** · Unter Einrichtung Zugang und Betriebsstart prüfen. Die gespeicherten Zugänge werden beim Start geladen.
- **Erfolgskontrolle** · Die Repositoryprüfung liefert wieder einen eindeutigen Zustand.
- **Beispiel** · Eine Änderung kann trotz Admin-Anmeldung noch blockiert sein.

Suchvarianten · Speichern gesperrt SCM nicht lesbar

Quelle `samuel/core/configuration_session.py` · [Anleitung – Projekt anbinden und Betrieb starten](../getting-started/setup.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-scopecreepdetected"></a>

### ScopeCreepDetected

**Ereignis · Planung** · Planverantwortliche Person

Die Planung enthält möglicherweise Arbeiten außerhalb des Auftrags.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Auftrag und betroffene Pfade vergleichen. Bei Bedarf den gewünschten Umfang klären.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:388` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-scored"></a>

### Scored

**Ereignis · Prüfung** · Prüfer und Operator

Eine Bewertung mit Punktzahl und Teilbefunden wurde aufgezeichnet.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Betroffene Kriterien prüfen. Ein hoher Wert kann ein fehlgeschlagenes Pflichtgate nicht aufheben.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:444` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-scoreobserved"></a>

### ScoreObserved

**Ereignis · Prüfung** · Prüfer und Operator

Eine Punktzahl wurde aus einer konkreten Gate-Auswertung abgeleitet.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Die maßgeblichen Einzelgates und Abnahmen ansehen. Der Score allein erteilt keine Freigabe.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/events.py:239` · [Anleitung – Codeänderung, Review und Merge](../workflows/review.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-secretriskdetected"></a>

### SecretRiskDetected

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

Ein Kandidatenwert zeigt ein Muster, das wie ein Geheimnis aussieht.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Den Fundort vertraulich prüfen und die ausgegebene Gate-Entscheidung beachten.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:410` · [Anleitung – PR-Gates und zusätzliche Prüfadapter](../assurance/gates.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-securitytripwiretriggered"></a>

### SecurityTripwireTriggered

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet eine ausgelöste Sicherheitskontrolle.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Die konkrete Kontrolle und ihren Befund prüfen.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:577 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-skeletonrebuilt"></a>

### SkeletonRebuilt

**Ereignis · Planung** · Planverantwortliche Person

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet den Neuaufbau der strukturellen Projektübersicht.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Keine Aktion nötig, wenn erwartet. Bei regulärem Fortschritt ist nichts zu tun. Bei fehlendem Kontext die erfassten Projektdateien prüfen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:714 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-startupblocked"></a>

### StartupBlocked

**Ereignis · Einrichtung** · Administrator

Eine Startvoraussetzung für den Dienst ist nicht erfüllt.

- **Einordnung** · Eine Einstellung oder Startvoraussetzung wird geprüft.
- **Nächster Schritt** · Die erste konkret benannte fehlende Voraussetzung in der Startdiagnose beheben.
- **Erfolgskontrolle** · Wirksame Werte und Betriebsbereitschaft nach dem vorgesehenen Start kontrollieren.
- **Beispiel** · Erfolgreiches Speichern kann vor dem Betriebsstart liegen.

Quelle `samuel/core/events.py:587` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-status-approved"></a>

### status:approved

**Auftrag** · Operator

Das Zustimmungslabel ist sichtbar.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Annahme unter Menschliche Planfreigabe für diese Planfassung prüfen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-status-done"></a>

### status:done

**Auftrag** · Operator

Der Abschlussstatus ist gesetzt.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · PR, Zielstand, Issue und Ergebnis unabhängig abgleichen.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-status-plan"></a>

### status:plan

**Auftrag** · Operator

Ein Planstatus ist gesetzt.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Aktuelle Fassung lesen und über den vorgesehenen Kanal entscheiden.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-status-wip"></a>

### status:wip

**Auftrag** · Operator

Das Arbeitslabel ist noch gesetzt.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Aktive Arbeit und nach einem Merge die Rückmeldung prüfen. Kein Schließen auf Verdacht.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/watch/handler.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-subject-too-large"></a>

### subject_too_large

**Prüfung** · Prüfer und Operator

Das Diff überschreitet das Größenlimit der Auswertung.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Umfang des Auftrags und betroffene Dateien prüfen. Nur einen vollständig prüfbaren Stand freigeben.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-t"></a>

## T

<a id="meldung-tamperdetected"></a>

### TamperDetected

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

Eine Manipulationsprüfung hat einen auffälligen Eingang oder eine unerwartete Änderung gemeldet.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Betroffene Quelle, Zeitpunkt und Signatur bzw. Änderungsstand klären.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:522` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-testruncompleted"></a>

### TestRunCompleted

**Ereignis · Prüfung** · Prüfer und Operator

Der Verifier hat ein Testergebnis erfasst. Eine grüne Meldung allein belegt bei einem Filter keine Trefferzahl.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Testname, Revision, Exitcode und Zahl wirklich ausgeführter Tests abgleichen. Auch ein vollständig übersprungener Test kann Exit 0 ergeben.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Exitcode 0 bei ausschließlich übersprungenen Tests genügt für den geforderten Einzeltest nicht.

Suchvarianten · Test fehlt null Treffer 0 passed skipped übersprungen

Quelle `samuel/core/events.py:340` · [Anleitung – Akzeptanzkriterien und Testausführung](../assurance/acceptance.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-tokenlimithit"></a>

### TokenLimitHit

**Ereignis · Modell** · Operator

Eine für diesen Schritt geltende Tokenbegrenzung wurde erreicht.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Den gemeldeten Schritt, Kontextumfang und das konfigurierte Limit prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/events.py:480` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-u"></a>

## U

<a id="meldung-unauthorizedchange"></a>

### UnauthorizedChange

**Ereignis · Schutz** · Verantwortliche Person für Sicherheit

**Nachweisgrenze.** Der Typ ist definiert. Für diese Alpha ist keine reguläre Ausgabe im Standardablauf belegt. Den tatsächlichen Vorgang an seiner Quelle prüfen.

Der Ereignistyp bezeichnet die Meldung einer Änderung außerhalb des autorisierten Ablaufs.

- **Einordnung** · Eine Schutzprüfung betrifft den aktuellen Stand.
- **Nächster Schritt** · Akteur, betroffenen Branch und Berechtigung im SCM abgleichen.
- **Erfolgskontrolle** · Ursache am unveränderten Stand klären und die zuständige Prüfung erneut bestätigen lassen.
- **Beispiel** · Bei Verdacht keine vertraulichen Werte in einen Kommentar kopieren.

Quelle `samuel/core/events.py:534 (Definition, direkter Aufruf nicht ermittelt)` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-unhandledcommand"></a>

### UnhandledCommand

**Ereignis · Betrieb** · Operator

Für einen eingegangenen Befehl wurde keine zuständige Verarbeitung gefunden.

- **Einordnung** · Eine interne Beobachtung betrifft den Verarbeitungspfad.
- **Nächster Schritt** · Befehlsname, aktives Workflowprofil und zuständigen Handler prüfen.
- **Erfolgskontrolle** · Die tatsächlich erreichte Folgestufe am selben Vorgang prüfen.
- **Beispiel** · Ein technischer Rückgabewert lässt das fachliche Ergebnis offen.

Quelle `samuel/core/events.py:567` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-unknown-commit"></a>

### unknown_commit

**Prüfung** · Prüfer und Operator

Der angegebene Commit war nicht auflösbar.

- **Einordnung** · Am Kandidaten liegt ein Prüfauftrag vor.
- **Nächster Schritt** · Genaues Repository, vollständige Revision und Erreichbarkeit abgleichen.
- **Erfolgskontrolle** · Prüfgegenstand, Einzelbefund und Pflichtstatus stimmen mit der Freigabe überein.
- **Beispiel** · Bei einem grünen Test zusätzlich die Zahl ausgeführter Fälle lesen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-unresolvedsymbol"></a>

### UnresolvedSymbol

**Ereignis · Planung** · Planverantwortliche Person

Ein importiertes Symbol konnte bei der Analyse keiner bekannten Quelle zugeordnet werden.

- **Einordnung** · Der Auftrag oder die Planfassung wird bearbeitet.
- **Nächster Schritt** · Symbol, Importpfad, Abhängigkeit und Zielversion am Kandidaten prüfen.
- **Erfolgskontrolle** · Prüfe, welche Fassung jetzt gültig ist und ob noch eine menschliche Antwort fehlt.
- **Beispiel** · Einen geänderten Plan getrennt vom ersten Entwurf prüfen.

Quelle `samuel/core/events.py:616` · [Anleitung – Störungen anhand des betroffenen Schritts untersuchen](../operations/diagnostics.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-w"></a>

## W

<a id="meldung-workflow-versuch-beendet"></a>

### Workflow-Versuch beendet

**Auftrag** · Operator

Das Ergebnis gehört zum genannten Versuch.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Fehlerphase, Grund, Vertrag und Kandidat vergleichen. Die Endmeldung allein gibt keine Wiederholung frei.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/slices/labels/projection.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-workflow-budget-state-locked"></a>

### workflow_budget:state_locked

**Modell** · Operator

Die lokale Zustandsdatenbank war beim Budgetzugriff belegt.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Parallele Schreibvorgänge prüfen und deren Ende abwarten.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-workflow-budget-workflow-token-budget-exhausted"></a>

### workflow_budget:workflow_token_budget_exhausted

**Modell** · Operator

Die Reservierung überschreitet das verbleibende Workflowbudget.

- **Einordnung** · Modellroute und Budget gelten für eine konkrete Aufgabe.
- **Nächster Schritt** · Verbrauch, Reservierungen und freigegebenes Limit prüfen.
- **Erfolgskontrolle** · Zeitfenster, Phase, Verbrauch und Ergebnis des zugehörigen Aufrufs stimmen überein.
- **Beispiel** · Eine erfolgreiche Zugangsprobe kann einem Budgetstopp bei der Planung vorausgehen.

Quelle `samuel/core/errors.py` · [Anleitung – Mein Auftrag steht](../workflows/stopp.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-workflowaborted"></a>

### WorkflowAborted

**Ereignis · Auftrag** · Operator

Der Workflow hat einen Abbruch gemeldet.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Abbruchgrund und letzte bestätigte Wirkung prüfen, bevor ein neuer Versuch begonnen wird.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:467` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-workflowblocked"></a>

### WorkflowBlocked

**Ereignis · Auftrag** · Operator

Der nächste Schritt ist für diesen Versuch gesperrt. Grund und unabhängig bestätigte Wirkungen getrennt betrachten.

- **Einordnung** · Auftrag, Auslöser und betreffende Ausführung müssen zusammenpassen.
- **Nächster Schritt** · Grundcode und Versuch im Issue oder Dashboard öffnen. Die angebotene Aktion richtet sich nach dem konkreten Grund.
- **Erfolgskontrolle** · Aktuellen Versuch und unabhängig bestätigte Wirkung im SCM vergleichen.
- **Beispiel** · Ein offenes Issue kann einen abgeschlossenen Fehlversuch enthalten.

Quelle `samuel/core/events.py:462` · [Anleitung – Fehler behandeln und den richtigen Wiederanlauf wählen](../workflows/recovery.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="meldung-workflowbudgetadmitted"></a>

### WorkflowBudgetAdmitted

**Ereignis · Modell** · Operator

Die Budgetprüfung hat den Auftrag mit einem Tokenlimit zugelassen. Planfreigabe, tatsächlicher Verbrauch und Ergebnis sind getrennt zu prüfen.

- **Einordnung** · Die Zulassung gilt für die konkrete Auftragsgrundlage und Budgetregel.
- **Nächster Schritt** · Bei erwarteter Zulassung ist keine Aktion nötig. Bei Abweichung Zuordnung, `token_limit` und Budgetregel kontrollieren.
- **Erfolgskontrolle** · Die Folgeaktion und den tatsächlichen Verbrauch über die zugehörigen Aufrufe prüfen.
- **Beispiel** · Ein zugelassener Auftrag kann später wegen fehlender Anbieterberechtigung anhalten.

Quelle `samuel/core/events.py:485` · [Anleitung – LLM-Routing, Tag- und Nachtbetrieb und OpenRouter-Benchmarks](../operations/modellbetrieb.md) · [A–Z](#meldungen-von-a-bis-z)

<a id="gruppe-z"></a>

## Z

<a id="meldung-zum-bearbeiten-melde-dich-als-admin-an"></a>

### Zum Bearbeiten melde dich als Admin an.

**Einrichtung · Rechte** · Benutzer

Das gelesene Konto kann die Einrichtung nicht ändern.

- **Einordnung** · Dem aktuellen Konto fehlt das Konfigurationsrecht.
- **Nächster Schritt** · Für Änderungen ein berechtigtes Admin-Konto verwenden. Die Anzeige eines Vorgangs oder einer Sperre zusätzlich beachten.
- **Erfolgskontrolle** · Als Admin ist Bearbeiten im zulässigen Zustand möglich.
- **Beispiel** · Ein eingeschränktes Konto kann die Konfiguration nicht speichern.

Suchvarianten · Benutzer Operator Felder grau nur lesen

Quelle `samuel/server.py` · [Anleitung – Projekt anbinden und Betrieb starten](../getting-started/setup.md) · [A–Z](#meldungen-von-a-bis-z)
