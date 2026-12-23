# PR-Gates und zusätzliche Prüfadapter

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Prüfungen und Nachweise](index.md) → **PR-Gates und zusätzliche Prüfadapter**
<!-- /Pfadanzeige -->

[SAM-, G- und F-Kennungen](../reference/diagnosecodes.md) · [Mein Auftrag steht](../workflows/stopp.md)

Ein Auftrag ist vor der Erstellung des Pull Requests stehen geblieben. In den Workflowdetails sind einige Prüfungen grün, eine rot, weitere wurden übersprungen. Für die nächste Handlung zählt die erste **verpflichtende** Prüfung, die den Kandidaten blockiert hat. Hier lässt sich anhand ihres Namens nachlesen, was sie am Code geprüft hat, ob sie im gewählten Profil sperrt und welchen Nachweis das Team für einen neuen Versuch braucht.

## Ergebnisse lesen

Zuerst den statischen Vorlauf untersuchen. Scope, geschützte Pfade, Architektur, Syntax, Branchrückstand, Löschumfang und verdrahtete Adapter wirken hier vor der Ausführung von Kandidatencode. Ein blockierender Vorbefund verhindert die nachfolgende Verifikation. `skipped_precondition` erklärt, warum ein späterer Prüfer kein Urteil hat. Warnungen, Fehler und deaktivierte Prüfer getrennt lesen.

**Zwei typische Fälle (illustrativ).** Eine API-Änderung erlaubt genau die Handler- und die Testdatei. Der Patch ändert zusätzlich eine nicht freigegebene Konfigurationsdatei. [ContractScope](#contractscope-prg-07b) blockiert bereits im Vorlauf. Das Team nimmt die zusätzliche Änderung aus dem Kandidaten oder klärt den erweiterten Auftrag mit einem neuen Plan. Die Kandidatentests konnten in diesem Durchlauf noch kein Urteil liefern.

Anders liegt der Fall nach einer fachlichen Abnahme: Ein weiterer Commit ändert den Handler. Die Tests können am neuen Stand bestehen, während die manuelle Bestätigung weiterhin zum alten Head gehört. [ACVerification](#acverification-prg-11) verlangt passende Evidence für den neuen Kandidaten. Die zuständige Person prüft dessen Verhalten und verwendet die für diesen Stand ausgegebene Abnahme.

## Interne Gates

| Prüfung | Prüffrage oder Wirkung | Status und Profil |
| --- | --- | --- |
| [BranchGuard (PRG-01)](#branchguard-prg-01) | Leere sowie wörtlich main/master benannte Candidate-Branches im CreatePR-Pfad ablehnen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [PlanComment (PRG-02)](#plancomment-prg-02) | Plantext mit mehr als 20 Zeichen verlangen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [MetadataBlock (PRG-03)](#metadatablock-prg-03) | Den Marker Agent-Metadaten im Plantext verlangen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [DiffNotEmpty (PRG-05)](#diffnotempty-prg-05) | Leeren Candidate-Diff erkennen. | `implemented`. Standard optional, Self optional, Audit Pflicht. |
| [SelfConsistency (PRG-06)](#selfconsistency-prg-06) | Im Plan genannte Dateibasename grob mit changed_files vergleichen. | `experimental`. Standard optional, Self optional, Audit Pflicht. |
| [ForbiddenPathGuard (PRG-07)](#forbiddenpathguard-prg-07) | Ohne PathRisk-Konfiguration einen kleinen Satz sensibler Dateipfade blockieren. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [ContractScope (PRG-07B)](#contractscope-prg-07b) | Jeden geänderten Candidate-Pfad gegen den freigegebenen, versionierten Contract-Scope prüfen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [SliceGate (PRG-08)](#slicegate-prg-08) | Neu hinzugefügte Python-from-Imports zwischen Slices erkennen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [PythonSyntax (PRG-09)](#pythonsyntax-prg-09) | Vorhandene geänderte Python-Blobs aus dem exakten Candidate-Head per CPython ast.parse prüfen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [ACVerification (PRG-11)](#acverification-prg-11) | Freigegebene Acceptance-Kriterien nur mit Evidence für exakt denselben Candidate, Contract und dieselbe Policy passieren lassen. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |
| [AcceptanceReadiness (PRG-12)](#acceptancereadiness-prg-12) | Vollständigkeit der Acceptance-Evidence als Readiness ausweisen, ohne eine zweite Verifikation zu behaupten. | `implemented`. Standard optional, Self optional, Audit Pflicht. |
| [BranchFreshness (PRG-13A)](#branchfreshness-prg-13a) | Abstand des gebundenen Head zur gebundenen Base messen. | `implemented`. Standard optional, Self optional, Audit Pflicht. |
| [DestructiveDiff (PRG-13B)](#destructivediff-prg-13b) | Große Löschungsüberhänge im vollständigen Diff blockieren. | `implemented`. Standard Pflicht, Self Pflicht, Audit Pflicht. |

## Zusätzliche Adapter

| Prüfung | Prüffrage oder Wirkung | Status und Profil |
| --- | --- | --- |
| [Konfigurierbarer Pfad-Risikoklassifikator](#ext-path-risk) | Konfigurierte sensitive Pfade blockieren und weitere Risikopfade melden. | `implemented`. `level=block` enforced, `level=warn` advisory. |
| [Python-Import-Symbolauflösung](#ext-symbol-resolution) | Neu importierte, nicht auflösbare Python-Top-Level-Module melden. | `experimental`. `all-gate-profiles` telemetry. |
| [Coverage-Dateipräsenz-Hinweis](#ext-coverage-diff) | Geänderte Python-Dateien ohne Treffer in coverage.xml melden. | `experimental`. `all-gate-profiles` telemetry. |
| [Commitgebundener Diff-Secret-Scanner](#sec-diff-secret-scan) | Hochpräzise Credentials im vollständigen Candidate-Diff blockieren und formatbasierte Risikosignale wertfrei dokumentieren. | `implemented`. `all-create-pr-workflows:blocking-rules` enforced, `all-create-pr-workflows:jwt-and-aws-id` advisory. |

Bei einem Coverage-Treffer wurde die Datei im Bericht gefunden. Ob die geänderte Zeile lief, bleibt offen. Der Secret-Scan untersucht hinzugefügte Zeilen. Ein präziser Fund kann blockieren; schwächere Formmuster können nur informieren. [Prüfreihenfolge und Adapter](../workflows/quellen/pipeline-pr-gates.md) · [Ausgelieferte Gateprofile](../reference/quellen/runtime-reference.md#konfigurierte-profile) · [Kriterien für Gate 11](acceptance.md)

## Verhalten und Nachweise im Detail

<a id="prg-01"></a>

### BranchGuard (PRG-01)

**BranchGuard.** Prüft nur den übergebenen Branchnamen; verhindert weder direkten Push noch ähnlich benannte oder bereits geschützte Refs.

**Bei fehlenden Daten oder Fehlern.** Required blockiert, optional erzeugt nur ein negatives Ergebnis.

**Aussage des Ergebnisses.** GateResult 1 im GateEvaluationCompleted. GateResult trägt Subject, die Entscheidung selbst verwendet nur branch.

Codefundstelle `gate_1_branch_guard` (`samuel/slices/pr_gates/gates.py:12`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-01--branchguard)

<a id="prg-02"></a>

### PlanComment (PRG-02)

**PlanComment.** Prüft nur Präsenz und Länge des zuletzt gefundenen Plan-/Metadatenkommentars.

**Bei fehlenden Daten oder Fehlern.** Fehlend oder zu kurz ergibt Gate-Failure.

**Aussage des Ergebnisses.** GateResult 2. Der gleiche Text wird in #515 gehasht, aber Inhalt/Freigabe werden hier nicht validiert.

Codefundstelle `gate_2_plan_comment` (`samuel/slices/pr_gates/gates.py:22`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-02--plancomment)

<a id="prg-03"></a>

### MetadataBlock (PRG-03)

**MetadataBlock.** Substring-Präsenzcheck ohne Schema, Feldvalidierung oder Provenienz.

**Bei fehlenden Daten oder Fehlern.** Fehlender Marker ergibt Failure.

**Aussage des Ergebnisses.** GateResult 3. Text ist Teil des Contract-Hash; Metadatenfelder selbst werden nicht geprüft.

Codefundstelle `gate_3_metadata_block` (`samuel/slices/pr_gates/gates.py:31`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-03--metadatablock)

<a id="prg-05"></a>

### DiffNotEmpty (PRG-05)

**DiffNotEmpty.** Prüft den vollständigen, commitgebundenen Diff auf nicht-whitespace Inhalt.

**Bei fehlenden Daten oder Fehlern.** Leerer Diff schlägt fehl.

**Aussage des Ergebnisses.** GateResult 5. Vollständig an EvaluationSubject aus #515 gebunden.

Codefundstelle `gate_5_diff_not_empty` (`samuel/slices/pr_gates/gates.py:40`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-05--diffnotempty)

<a id="prg-06"></a>

### SelfConsistency (PRG-06)

**SelfConsistency.** Passiert bei fehlenden Daten/Dateireferenzen und blockiert nur, wenn mehr als die Hälfte der extrahierten Basenames fehlt.

**Bei fehlenden Daten oder Fehlern.** Mehrheit fehlend ergibt Failure; sonst Erfolg trotz Lücken.

**Aussage des Ergebnisses.** GateResult 6. changed_files ist Subject-gebunden, Plantext über Contract-Hash.

Codefundstelle `gate_6_self_consistency` (`samuel/slices/pr_gates/gates.py:49`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-06--selfconsistency)

<a id="prg-07"></a>

### ForbiddenPathGuard (PRG-07)

**ForbiddenPathGuard.** Fallback-Pfadfilter; bei konfiguriertem PathRisk delegiert er vollständig und prüft keinen Issue-/Contract-Scope.

**Bei fehlenden Daten oder Fehlern.** Leere Dateiliste oder Treffermuster schlägt fehl; delegierter Modus besteht.

**Aussage des Ergebnisses.** GateResult 7. changed_files aus EvaluationSubject.

Codefundstelle `gate_7_scope_guard` (`samuel/slices/pr_gates/gates.py:73`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-07--forbiddenpathguard)

<a id="prg-07b"></a>

### ContractScope (PRG-07B)

**ContractScope.** Required Gate 7b prüft vollständige changed_files gegen exakte FILE-/PATH-Einträge des Acceptance Contract Schema v2. Nur ausdrücklich erlaubte Architecture-Expansion kann zusätzliche Pfade aus config/architecture.json öffnen; deren blocked_scopes gewinnen.

**Bei fehlenden Daten oder Fehlern.** Out-of-Scope blockiert. Fehlender/leerer/ungültiger/mehrdeutiger oder stale Scope sowie nicht kanonische Changed-Files und eine nötige, aber fehlende, unlesbare oder rollenlos aufgelöste Architekturpolicy ergeben missing_evidence/not_evaluated.

**Aussage des Ergebnisses.** GateResult 7b und OutOfScopeDiff tragen strukturierte Scope-Evidence einschließlich Subject, Scope-Schema, vollständiger Dateiliste, Diff-Größe/-Digest und Out-of-Scope-Pfaden. Repository, Base, Head, Contract-Hash und kombinierter Gate-/Architektur-Policy-Digest stammen aus demselben EvaluationSubject; Diff und Changed-Files aus dessen vollständigem Compare.

Codefundstelle `class AcceptanceScope` (`samuel/core/acceptance.py:389`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-07b--contractscope)

<a id="prg-08"></a>

### SliceGate (PRG-08)

**SliceGate.** Prüft vollständigen Diff, aber ausschließlich echte hinzugefügte from samuel.slices.X import-Zeilen in Slice-Dateien; andere Sprachen, import-Formen und bestehender Code sind nicht umfasst.

**Bei fehlenden Daten oder Fehlern.** Erkannter Cross-Slice-from-Import schlägt fehl; nicht erfasste Formen sind außerhalb des Vertrags.

**Aussage des Ergebnisses.** GateResult 8 mit Subject. Vollständiger Diff aus EvaluationSubject.

Codefundstelle `gate_8_slice_gate` (`samuel/slices/pr_gates/gates.py:304`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-08--slicegate)

<a id="prg-09"></a>

### PythonSyntax (PRG-09)

**PythonSyntax.** Kein Lint, Typecheck oder Test; Nicht-Python und bestätigte Löschungen sind not_applicable, unerwartet fehlende oder nicht lesbare Blobs schlagen fehl.

**Bei fehlenden Daten oder Fehlern.** Syntax-, Revisions-, Encoding-, Missing- und Ressourcenfehler blockieren im Required-Profil fail-closed.

**Aussage des Ergebnisses.** GateResult 9 mit passed/failed/not_applicable, CPython-AST-Version und vollständigem EvaluationSubject. SCM-Port liest jeden Blob aus EvaluationSubject.head_sha; Base, Head, Contract und Policy stammen aus demselben Subject.

Codefundstelle `gate_9_python_syntax` (`samuel/slices/pr_gates/gates.py:379`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-09--pythonsyntax)

<a id="prg-11"></a>

### ACVerification (PRG-11)

**ACVerification.** Nach bestandenem Required-Preflight fordert der CreatePR-Handler genau einmal strukturierte Evidence vom ACVerificationHandler an; Gate 11 validiert diese Evidence ohne zweite Verifier-Ausführung. Bei einem Required-Preflight-Fehler bleibt Gate 11 explizit skipped_precondition und startet keinen Candidate-Prozess. Alle erforderlichen Kriteriums-IDs müssen status=passed tragen. Checkboxzustände werden ignoriert.

**Bei fehlenden Daten oder Fehlern.** Fehlende, mehrdeutige, veraltete oder fehlerhafte Evidence sowie manual_pending/not_applicable/unknown blockieren fail-closed.

**Aussage des Ergebnisses.** GateResult 11 plus AcceptanceEvidence mit Contract, Approval-Receipt und kriteriumsweisen Statuswerten. AcceptanceEvidence trägt den vollständigen EvaluationSubject und exakt denselben Contract-Hash; dessen Policy-Digest enthält die bootstrapgebundene TEST-Runner-Policy und das Candidate-Prozessumgebungsprofil.

Codefundstelle `gate_11_ac_verification` (`samuel/slices/pr_gates/gates.py:452`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-11--acverification)

<a id="prg-12"></a>

### AcceptanceReadiness (PRG-12)

**AcceptanceReadiness.** Fasst kriteriumsweise Evidence-Status zusammen; nur ein nichtleerer, vollständig bestandener Ergebnissatz ist abschlussbereit.

**Bei fehlenden Daten oder Fehlern.** Fehlende Evidence, leere Verträge und alle nicht bestandenen Statuswerte sind nicht abschlussbereit.

**Aussage des Ergebnisses.** GateResult 12 mit Readiness-Status und Zahl offener Ergebnisse. Verwendet dieselbe AcceptanceEvidence wie Gate 11.

Codefundstelle `gate_12_ready_to_close` (`samuel/slices/pr_gates/gates.py:612`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-12--acceptancereadiness)

<a id="prg-13a"></a>

### BranchFreshness (PRG-13A)

**BranchFreshness.** git rev-list --count head..base; blockiert erst oberhalb 50 Commits und bei Nichtprüfbarkeit.

**Bei fehlenden Daten oder Fehlern.** Fehlender Subject, Gitfehler oder >50 blockiert.

**Aussage des Ergebnisses.** GateResult 13a. Exakte Base-/Head-SHAs aus EvaluationSubject.

Codefundstelle `gate_13a_branch_freshness` (`samuel/slices/pr_gates/gates.py:648`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-13a--branchfreshness)

<a id="prg-13b"></a>

### DestructiveDiff (PRG-13B)

**DestructiveDiff.** Blockiert nur bei mehr als 50 Löschzeilen und mehr als dreifachem Verhältnis zu Hinzufügungen.

**Bei fehlenden Daten oder Fehlern.** Leerer oder unter Schwellwert liegender Diff besteht.

**Aussage des Ergebnisses.** GateResult 13b. Vollständiger Diff aus EvaluationSubject.

Codefundstelle `gate_13b_destructive_diff` (`samuel/slices/pr_gates/gates.py:693`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#prg-13b--destructivediff)

<a id="ext-path-risk"></a>

### Konfigurierbarer Pfad-Risikoklassifikator (EXT-PATH-RISK)

**Konfigurierbarer Pfad-Risikoklassifikator.** Klassen level=block liefern passed=false; warn-Klassen liefern passed=true mit Hinweis. Prüft Pfade, nicht Diff-Inhalt.

**Bei fehlenden Daten oder Fehlern.** Fehlende/ungültige path_risk.json deaktiviert den External-Gate und Gate 7 übernimmt den Fallback.

**Aussage des Ergebnisses.** External GateResult path_risk. changed_files und GateResult sind EvaluationSubject-gebunden.

Codefundstelle `class PathRiskGate` (`samuel/slices/path_risk/gate.py:58`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ext-path-risk--konfigurierbarer-pfad-risikoklassifikator)

<a id="ext-symbol-resolution"></a>

### Python-Import-Symbolauflösung (EXT-SYMBOL-RESOLUTION)

**Python-Import-Symbolauflösung.** Prüft fünf lokale/Lockfile/Stdlib-Quellen, publiziert Findings, gibt aber auch bei unresolved passed=true zurück.

**Bei fehlenden Daten oder Fehlern.** Nicht auflösbar ist telemetry/advisory, kein Block.

**Aussage des Ergebnisses.** UnresolvedSymbol und External GateResult. Diff und changed_files aus EvaluationSubject; Lockfile/Working-Tree-Quellen sind nicht vollständig commitisoliert.

Codefundstelle `class SymbolResolutionGate` (`samuel/slices/symbol_resolution/gate.py:109`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ext-symbol-resolution--python-import-symbolauflösung)

<a id="ext-coverage-diff"></a>

### Coverage-Dateipräsenz-Hinweis (EXT-COVERAGE-DIFF)

**Coverage-Dateipräsenz-Hinweis.** Fehlende, unlesbare oder negative Coverage besteht immer mit passed=true; misst weder Diff-Coverage noch Schwellenwert.

**Bei fehlenden Daten oder Fehlern.** Alle Datenfehler sind No-op/telemetry, nie blockierend.

**Aussage des Ergebnisses.** Nur External GateResult-Reason. changed_files ist Subject-gebunden; coverage.xml besitzt keine Head-/Tool-Bindung.

Codefundstelle `class CoverageDiffGate` (`samuel/slices/coverage_gate/gate.py:75`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#ext-coverage-diff--coverage-dateipräsenz-hinweis)

<a id="sec-diff-secret-scan"></a>

### Commitgebundener Diff-Secret-Scanner (SEC-DIFF-SECRET-SCAN)

**Commitgebundener Diff-Secret-Scanner.** DiffSecretGate scannt im CreatePR-Pfad ausschließlich hinzugefügte Zeilen des vollständigen, unveränderlichen Base-/Head-Diffs. Zugewiesene Secrets, Bearer-, GitHub-/sk-Präfixe und PEM-Private-Key-Marker blockieren; JWT-Form und AWS-Access-Key-ID sind advisory. Entfernte Secret-Zeilen blockieren die Bereinigung nicht.

**Bei fehlenden Daten oder Fehlern.** Ein blockierender Regelfund liefert passed=false; advisory Regeln liefern passed=true plus SecretRiskDetected. Scanner-Ausnahmen blockieren vor GatesPassed und PR-Erstellung.

**Aussage des Ergebnisses.** Commitgebundene GateFailed-/GateEvaluationCompleted-Evidence für blockierende Regeln; SecretRiskDetected bindet advisory Regel-IDs und Diff-Zeilen an denselben Subject. Trefferwerte werden nie ausgegeben. GateContext.diff stammt aus EvaluationSubject.base_sha...head_sha; GateResult und GateEvaluationCompleted tragen denselben Subject einschließlich Contract- und Policy-Bindung.

Codefundstelle `SECRET_RULES` (`samuel/core/security_policy.py:42`) · [Kontrollmatrix mit Status und Quellen](quellen/capability-matrix.md#sec-diff-secret-scan--commitgebundener-diff-secret-scanner)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#pr-gates-und-zusätzliche-prüfadapter) |
