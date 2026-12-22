# Diagnosecodes für Fehlerbericht und DEBUG

[Handbuch](../index.md) → [Referenz](index.md) → Diagnosecodes

Eine Kennung bezeichnet einen Ort oder eine Beobachtung. Lies immer das **Ergebnis** daneben. Im [Fehlerbericht](../operations/debug.md) kann eine fachliche Sperre unmittelbar vor einem technisch normalen `RETURN` stehen. Einträge mit `START` und `RETURN` verlangen allein keine Aktion. `UNWIND` bedeutet, dass eine Ausnahme den Aufruf verlassen hat.

**Rollen.** Operatoren, Auditoren und Administratoren mit `diagnostics:read` können den Versuch lesen. Der Operator verfolgt den Auftrag. Der Administrator pflegt Dienst, Zugänge und Konfiguration. Eine Entscheidung am Plan, an einer Abnahme oder im SCM erfordert zusätzlich die dort vorgesehenen Rechte.

## Dienst und Protokoll

| Kennung und Ergebnis | Ursache und Auswirkung | Handlung und Erfolgskontrolle |
| --- | --- | --- |
| `SAM-10000` START / STOP | Der lokale Recorder wurde eingerichtet oder geschlossen. | Bei geplantem Start oder Ende keine Aktion nötig. Betriebsbereitschaft separat unter Status prüfen. |
| `SAM-10001` UNAVAILABLE | DEBUG konnte die Verfolgung nicht starten, etwa bei belegten Monitoring-Plätzen. Die Funktionsspur fehlt. | Admin prüft Python-Laufzeit und konkurrierende Monitorings. Nach dem regulären Neustart „Aufrufverfolgung aktiv“ prüfen. |
| `SAM-10002` WARNING / ERROR / CRITICAL | Eine Logger-Meldung erreichte den Recorder. Er speichert die Schwere ohne Text. | Zeitpunkt mit **Probleme**, Dienst und betroffenem Schritt abgleichen. Beseitigung über die erfolgreiche Operation prüfen. |
| `SAM-10003` START / RETURN / UNWIND | Allgemeiner Befehl ohne eigene feste Kennung. Der Name ist in dieser Zeile nicht enthalten. | Aufrufer und benachbarte Ergebnisse im selben Versuch prüfen. Bei unklarer Zuordnung diese offenlassen. |
| `SAM-10004` | Fehler beim Aufzeichnen eines Funktionsereignisses. Teile der Spur fehlen möglicherweise. | Admin sichert den Auszug und prüft Laufzeit und Reproduzierbarkeit. Neue Aufnahme auf Verfolgungsfehler kontrollieren. |
| `SAM-10005` | Eine Diagnosezeile war ungültig oder konnte nicht vorbereitet werden. | Programmrevision, Format und ersten betroffenen Schritt prüfen lassen. Neue Auswahl auf Schreibfehler und erwartete Einträge prüfen. |
| `SAM-10006` | Schreiben des gepufferten Blocks scheiterte. Einträge können fehlen. | Admin prüft Speicherplatz, Inodes, Eigentümer und private Dateirechte unter `diagnostics`. Neuen Eintrag nach Behebung nachlesen. |
| `SAM-10007` | Der Ausschnitt war nicht lesbar. | Admin prüft Verzeichnis, Dateischutz und Lesbarkeit der Segmente. **Neu laden**, Versuch wählen und die Vorschau kontrollieren. |

`SAM-10004` bis `SAM-10007` können als Statuswarnung außerhalb der Datei erscheinen. Den genauen Hinweis mit Uhrzeit getrennt sichern. Das Fehlen einer Zeile ist kein Nachweis einer erfolgreichen Operation.

## Modell, Planung und Umsetzung

| Kennung und Ergebnis | Beobachtung | Handlung und Erfolgskontrolle |
| --- | --- | --- |
| `SAM-30001` BLOCKED | `LLMBudgetBlocked`. Die lokale Budgetprüfung hat die Fortsetzung gesperrt. | [Budgetphase, Reservierung und Limit](../workflows/stopp.md#modell) prüfen. Zulässige Fortsetzung und Verbuchung kontrollieren. |
| `SAM-40000` START / RETURN / UNWIND | `PlanIssue` oder `ReplanIssue` wurde aufgerufen. | Planfassung oder konkreten Stopp im Issue prüfen. |
| `SAM-40001` POSTED | `PlanPosted` meldet einen veröffentlichten Plan. | Plankommentar und aktuellen Stand lesen. [Menschliche Freigabe](../workflows/plan-approval.md) getrennt prüfen. |
| `SAM-40002` RETRY | `PlanRetry` meldet eine Wiederholung der Planung. | Keinen zweiten Start auslösen. Nächsten Befund oder neuen Plan abwarten. |
| `SAM-40003` REJECTED | `PlanReplanRejected` meldet eine abgewiesene Planungsaktion. | Aktiven Plan und Grund lesen. Nur bei Bedarf ausdrücklich neu planen und neue Fassung kontrollieren. |
| `SAM-40004` BLOCKED | `PlanBlocked`. Die Planung hält an. | Fehlende Voraussetzung oder Modellstörung unter [Mein Auftrag steht](../workflows/stopp.md#start) klären. Neuen Plan prüfen. |
| `SAM-40005` WARNING | `ScopeCreepDetected` weist auf eine mögliche Ausweitung hin. | Auftrag, freigegebene Pfade und Diff vergleichen. Abweichung vor Fortsetzung klären. |
| `SAM-40006` SKIPPED | `NoTemplateAnchor`. Kein eindeutiger Vorlagenbezug für die Ableitung. | Betroffenes Element und eindeutige Stelle im Template ermitteln. Ziel im Plan nachlesen. |
| `SAM-40007` UNAVAILABLE | `NoLocalStylesheet`. Keine zuordenbare lokale CSS-Datei ermittelt. | Einbindung und relativen Pfad im aktuellen Stand prüfen. Keine Datei aufgrund des Hinweises erfinden. |
| `SAM-40008` UNAVAILABLE | `NoMatchingRule`. Es wurde keine passende CSS-Regel abgeleitet. | Selektor und tatsächliche Stile am Element prüfen. Belegte Stelle oder begründete neue Regel im Plan kontrollieren. |
| `SAM-50000` START / RETURN / UNWIND | Die Umsetzung `Implement` wurde aufgerufen. | Branch, Commit und echten Diff prüfen. |
| `SAM-50001` FAILED | `ImplementationFailed`. Die Umsetzung meldet einen Fehler. | Erstbefund, Planumfang und schon vorhandene Commits abgleichen. Nach Korrektur den gültigen Kandidaten kontrollieren. |
| `SAM-50002` REJECTED | `CandidateSubmissionRejected`. Die Einreichung wurde abgewiesen. | Ablehnungsgrund, Herkunft, Vertrag, Basis und Head prüfen. Nur die bestätigte Einreichung weiterverfolgen. |

Die drei Hinweise zur HTML- und CSS-Zuordnung entscheiden für sich weder über einen Stopp noch über den erlaubten Umfang. [Planung verstehen](../overview/planning.md)

## Prüfung, Review und Abschluss

| Kennung und Ergebnis | Beobachtung | Handlung und Erfolgskontrolle |
| --- | --- | --- |
| `SAM-60000` START / RETURN / UNWIND | Die Bewertung `Evaluate` wurde aufgerufen. Im Standardprofil laufen die PR-Gates über `CreatePR`. Dort ist diese Kennung kein erwarteter Prüfnachweis. | Kandidat und vollständige Auswertung prüfen. |
| `SAM-60001` FAILED | `GateFailed` meldet einen Gatebefund. | Gate-ID, Pflichtstatus und Ursache lesen. Für denselben Head Ergebnis des Pflichtgates kontrollieren. |
| `SAM-60002` FAILED | `ACFailed` meldet ein einzelnes Akzeptanzkriterium. | Kriterien-ID und Einzelbefund öffnen. [Fehler und offene Sichtprüfung](../workflows/stopp.md#gate11) getrennt bearbeiten. |
| `SAM-70000` START / RETURN / UNWIND | `Review` wurde aufgerufen. | Entscheidung und Beanstandungen für den zugehörigen Commit lesen. |
| `SAM-70001` BLOCKED | `ReviewBlocked` sperrt die Freigabe. | Beanstandung klären, nach der Korrektur neues Urteil und gebundene Nachweise kontrollieren. |
| `SAM-70002` FAILED | `PRCreationFailed` meldet einen Fehler bei der PR-Anlage. | Zuerst nach einem schon vorhandenen PR für Branch und Head suchen. Vor Wiederholung Rechte und Rückmeldung prüfen. |
| `SAM-80001` BLOCKED | `WorkflowBlocked`. Der Versuch wurde gesperrt. | Grund und Fehlerphase im Issue lesen. [Gebundene Aktion](../workflows/stopp.md) wählen und den Folgestand kontrollieren. |
| `SAM-80002` SKIPPED | `IssueSkipped`. Das Issue wurde übersprungen. | Auswahlgrund, Zuständigkeit und vorhandenen Lauf prüfen. Bei beabsichtigtem Ausschluss keine Aktion nötig. |
| `SAM-80003` BLOCKED | `ResumeBlocked`. Der technische Wiederanlauf ist gesperrt. | Checkpoint, tatsächlichen Remote-Stand und Berechtigung vergleichen. Nur nach bestätigter Fortsetzbarkeit [fortsetzen](../workflows/recovery.md#resume). |

## Gate-Kennungen

`G-` mit der ID zeigt eine Meldung des internen Gates. Der Buchstabe in `G-7b`, `G-13a` und `G-13b` gehört zur ID. Prüfe je Profil, ob die Prüfung verbindlich ist. Die [Gate-Referenz](../assurance/gates.md) erklärt Regeln, Ausnahmen und Nachweis.

| Kennung | Prüfung | Was du am betroffenen Stand vergleichst |
| --- | --- | --- |
| `G-1` | BranchGuard | Arbeitsbranch vorhanden und zulässig |
| `G-2` | PlanComment | Existenz und Umfang des zugehörigen Plankommentars |
| `G-3` | MetadataBlock | Block Agent-Metadaten im Plan |
| `G-5` | DiffNotEmpty | Änderungen zwischen Basis und Head |
| `G-6` | SelfConsistency | Dateinamen im Plan und geänderte Pfade |
| `G-7` | ForbiddenPathGuard | Geänderte Dateien und geschützte Pfadmuster |
| `G-7b` | ContractScope | Vertrag, erlaubte Pfade und Architekturregel |
| `G-8` | SliceGate | Import und erlaubte Modulgrenzen |
| `G-9` | PythonSyntax | Dateizugriff, Größenlimit und Python-Syntax |
| `G-11` | ACVerification | Ergebnisse der Einzelkriterien für Vertrag und Head |
| `G-12` | AcceptanceReadiness | Vollständigkeit und Verwertbarkeit der Nachweise |
| `G-13a` | BranchFreshness | Historie von Basis und Kandidat |
| `G-13b` | DestructiveDiff | Gelöschte und hinzugefügte Zeilen im Verhältnis zum Auftrag |

| Ergebnis | Bedeutung und nächste Prüfung |
| --- | --- |
| `START` | Die Prüfung beginnt. Ergebnis abwarten. |
| `PASSED` | Dieses Gate war erfolgreich. Weitere Pflichtprüfungen lesen. |
| `FAILED` | Kriterium verletzt. Einzelbefund und Stand prüfen. |
| `ERROR` | Technische Auswertung gestört. Prüfweg untersuchen. |
| `MISSING_EVIDENCE` | Erforderlicher Nachweis fehlt. Herkunft und Zuordnung prüfen. |
| `NOT_APPLICABLE` | Anwendbarkeit und Profil prüfen. Gilt nicht pauschal als Erfolg. |
| `SKIPPED_PRECONDITION` | Voraussetzung nicht erfüllt. Zuerst den vorgelagerten Befund beheben. |
| `MANUAL_PENDING` | Menschliche Entscheidung offen. Vor einer Abnahme alle übrigen Befunde prüfen. |
| `NOT_EVALUATED` | Keine Auswertung für dieses Gate. Ursache im Prüflauf suchen. |

**Technische Herkunft.** `samuel/adapters/diagnostics.py` ordnet Befehle und Ereignisse zu. `samuel/adapters/function_trace.py` erzeugt die `F-`-Kennungen, `samuel/adapters/system_log.py` begrenzt das Journal und `samuel/core/gate_metadata.py` definiert die internen Gates. [F-Kennung auflösen](../operations/debug.md#funktionskennung-auflösen) · [Meldungen A–Z](meldungen.md) · [Störung eingrenzen](../workflows/stopp.md)
