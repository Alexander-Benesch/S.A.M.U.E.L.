# Technische Gründe und Rückgabewerte

[Mein Auftrag steht](../workflows/stopp.md) · [Meldungen A–Z](meldungen.md) · [Systemdiagnose](diagnosecodes.md)

Dieses Register erschließt 485 feste Zeichenfolgen aus Ausnahmeaufrufen und strukturierten Rückgabefeldern. Es enthält auch interne Zustände und positive Bestätigungen. Die Hinweise gelten für die jeweilige Gruppe. Die erste Fundstelle dient zum Nachschlagen am Produktstand. Sie beweist keine Ausgabe im Dashboard. Zur Entscheidung immer das konkrete Ergebnis und den betroffenen Stand lesen.

## Anmeldung und Berechtigungen

Als Admin Anmeldung, Rollen und Gültigkeit prüfen. Ist die Entscheidung einer Person erforderlich, genügt ein Botkonto nicht. Nach der Korrektur mit der vorgesehenen Rolle erneut lesen. [Anleitung](../operations/dashboard.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `authentication_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/auth/local.py:238` |
| `authentication_rate_limited` | Anmeldeversuche sind begrenzt. Pause einhalten und Zugang prüfen. | `samuel/adapters/auth/local.py:225` |
| `forbidden` | Berechtigung für die konkrete Operation prüfen. | `samuel/server.py:3877` |
| `human_actor_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/api/webhooks.py:752` |
| `identity_already_initialized` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/identity.py:140` |
| `identity_automation_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/identity.py:448` |
| `identity_automation_principal_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/identity.py:419` |
| `identity_last_administrator` | Letzten Administrationszugang erhalten. Vor Änderungen einen weiteren berechtigten Zugang bestätigen. | `samuel/adapters/auth/local.py:355` |
| `identity_metadata_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/identity.py:128` |
| `identity_not_active` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/auth/local.py:228` |
| `identity_password_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/auth/local.py:59` |
| `identity_principal_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/auth/local.py:344` |
| `identity_recovery_not_pending` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/adapters/state/identity.py:179` |
| `identity_recovery_principal_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/identity.py:188` |
| `identity_recovery_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/identity.py:172` |
| `identity_roles_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/auth/local.py:68` |
| `identity_timestamp_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/identity.py:31` |
| `identity_token_lifetime_invalid` | Zeitraum oder Gültigkeit prüfen. | `samuel/adapters/auth/local.py:417` |
| `identity_token_permissions_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/auth/local.py:412` |
| `identity_username_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/identity.py:165` |
| `identity_username_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/auth/local.py:45` |
| `identity_write_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/identity.py:162` |
| `session_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/server.py:3877` |
| `unauthorized` | Anmeldung und Gültigkeit des Zugangs prüfen. | `samuel/adapters/api/rest.py:48` |

## Aufbewahrung und Löschfreigaben

Betreiber prüft Profil, Frist, betroffene Kategorie, Freigabe und unveränderte Daten. Bei Abweichung keine Löschung durchführen. Ergebnis und Beleg getrennt kontrollieren. [Anleitung](../operations/privacy.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `retention_anchor_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:441` |
| `retention_approval_category_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1929` |
| `retention_approval_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/privacy/retention.py:147` |
| `retention_catalog_source_unconfigured` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:83` |
| `retention_catalog_source_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/privacy/retention.py:90` |
| `retention_category_field_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:398` |
| `retention_category_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:388` |
| `retention_category_not_reviewed` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:226` |
| `retention_category_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1969` |
| `retention_category_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/privacy/retention.py:154` |
| `retention_classification_incomplete` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:240` |
| `retention_config_field_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:267` |
| `retention_config_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:251` |
| `retention_cutoff_not_yet_eligible` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:214` |
| `retention_enforce_not_configured` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:207` |
| `retention_execution_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1936` |
| `retention_execution_category_not_allowlisted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/retention.py:159` |
| `retention_external_category_unconfigured` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:115` |
| `retention_external_category_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/privacy/retention.py:102` |
| `retention_external_contract_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/privacy/retention.py:109` |
| `retention_field_classification_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:467` |
| `retention_field_unclassified` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:131` |
| `retention_field_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/privacy/retention.py:138` |
| `retention_grant_cutoff_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/privacy/retention.py:309` |
| `retention_grant_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/privacy/retention.py:301` |
| `retention_legacy_anonymize_setting` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/retention.py:262` |
| `retention_managed_backup_dir_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:357` |
| `retention_managed_backup_directory_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/privacy/retention.py:618` |
| `retention_managed_backup_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/privacy/retention.py:636` |
| `retention_managed_backup_unregistered` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/privacy/retention.py:628` |
| `retention_payload_classification_incomplete` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/retention.py:436` |
| `retention_period_below_profile_minimum` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/retention.py:215` |
| `retention_period_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:112` |
| `retention_plan_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/privacy/retention.py:220` |
| `retention_plan_identity_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:172` |
| `retention_policy_review_stale` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/privacy/retention.py:234` |
| `retention_profile_category_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:316` |
| `retention_profile_field_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:300` |
| `retention_profile_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/retention.py:295` |
| `retention_profile_role_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/retention.py:329` |
| `retention_profile_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/retention.py:289` |
| `retention_receipt_identity_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/privacy/retention.py:280` |
| `retention_timestamp_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:1944` |
| `state_retention_anchor_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2772` |
| `state_retention_authority_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2848` |
| `state_retention_category_not_allowlisted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:2567` |
| `state_retention_classification_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2864` |
| `state_retention_cutoff_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2762` |
| `state_retention_delete_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/state/sqlite.py:2899` |
| `state_retention_digest_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2557` |
| `state_retention_emergency_stop` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:2831` |
| `state_retention_evidence_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2572` |
| `state_retention_execution_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2500` |
| `state_retention_execution_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2937` |
| `state_retention_grant_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2581` |
| `state_retention_plan_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/state/sqlite.py:2890` |
| `state_retention_plan_empty` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:2885` |
| `state_retention_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2699` |
| `state_retention_table_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/state/sqlite.py:2397` |
| `state_retention_transition_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2550` |

## Wiederherstellung und Abgleich

Betreiber vergleicht gesicherte Quelle, Identität, Auditbezug und tatsächlichen SCM-Stand. Bei offenem Abgleich keine Verarbeitung erzwingen. Abschluss im Zustandsbericht nachlesen. [Anleitung](../operations/restore.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `state_backup_exists` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/sqlite.py:1885` |
| `state_backup_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:1898` |
| `state_backup_target_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:1880` |
| `state_managed_backup_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/sqlite.py:2433` |
| `state_managed_backup_path_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/privacy/retention.py:858` |
| `state_managed_backup_path_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/slices/privacy/retention.py:850` |
| `state_managed_backup_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/privacy/retention.py:877` |
| `state_reconcile_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1693` |
| `state_reconcile_audit_epoch_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4790` |
| `state_reconcile_classification_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4727` |
| `state_reconcile_entry_duplicate` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/sqlite.py:4663` |
| `state_reconcile_entry_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4626` |
| `state_reconcile_entry_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:4758` |
| `state_reconcile_inventory_incomplete` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:4834` |
| `state_reconcile_operation_inactive` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:4647` |
| `state_reconcile_operation_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1633` |
| `state_reconcile_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:4732` |
| `state_reconcile_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2826` |
| `state_reconcile_scan_incomplete` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:4748` |
| `state_reconcile_scm_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/cli.py:1668` |
| `state_reconcile_unresolved` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/state/sqlite.py:4846` |
| `state_reconcile_workspace_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/state_reconcile/handler.py:35` |
| `state_restore_audit_epoch_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2032` |
| `state_restore_integrity_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:2209` |
| `state_restore_interrupted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:1972` |
| `state_restore_operation_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2373` |
| `state_restore_reconcile_open` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:2099` |
| `state_restore_sentinel_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2060` |
| `state_restore_sentinel_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/state/sqlite.py:1931` |
| `state_restore_sentinel_write_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:1959` |
| `state_restore_source_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/state/sqlite.py:2335` |
| `state_restore_source_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:2021` |
| `state_restore_source_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1605` |
| `state_restore_source_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/state/sqlite.py:1923` |
| `state_restore_supersession_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/state/sqlite.py:2104` |
| `state_restore_supersession_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:2037` |

## Zustand und Sperren

Operator prüft den Zustand lesend, aktive Eigentümer und ausstehende Wirkung. Bei abweichender Identität oder Schema Dienststand und Sicherung abgleichen. Keine Sperrdatei von Hand löschen. [Anleitung](../operations/quellen/state-store.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `already_claimed` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/bound.py:267` |
| `authority` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:3686` |
| `authority_checkpoint_clear_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:945` |
| `authority_intent_write_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:2687` |
| `authority_reconcile_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/implementation/handler.py:1330` |
| `checkpoint` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:3852` |
| `state_audit_config_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:1566` |
| `state_authority_binding_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/state.py:66` |
| `state_authority_metadata_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:1681` |
| `state_authority_witness_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:546` |
| `state_authority_witness_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:539` |
| `state_authority_witness_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/state/sqlite.py:567` |
| `state_authority_witness_write_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:608` |
| `state_claim_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1589` |
| `state_claim_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:3770` |
| `state_claim_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:3759` |
| `state_claim_transition_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:3718` |
| `state_corrupt` | Zustand kann beschädigt sein. Schreibzugriffe anhalten und gesicherte Wiederherstellung klären. | `samuel/adapters/state/sqlite.py:259` |
| `state_filesystem_remote` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/state/sqlite.py:163` |
| `state_filesystem_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/state/sqlite.py:140` |
| `state_intent_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:3974` |
| `state_intent_transition_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:3916` |
| `state_io_error` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:260` |
| `state_legacy_archive_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/legacy.py:271` |
| `state_legacy_archive_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/legacy.py:278` |
| `state_legacy_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/state/legacy.py:103` |
| `state_legacy_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/state/legacy.py:133` |
| `state_legacy_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/legacy.py:180` |
| `state_legacy_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/state/legacy.py:46` |
| `state_legacy_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/state/legacy.py:202` |
| `state_lifecycle_lock_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:315` |
| `state_locked` | Die Zustandsdatenbank ist belegt. Aktive Schreiber prüfen und deren Ende abwarten. | `samuel/adapters/state/sqlite.py:255` |
| `state_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:291` |
| `state_observation_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/legacy.py:337` |
| `state_path_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/state/sqlite.py:289` |
| `state_payload_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:199` |
| `state_permissions_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/state/sqlite.py:516` |
| `state_readonly` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:257` |
| `state_readonly_action_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:1552` |
| `state_schema_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:1598` |
| `state_schema_too_new` | Datenstand ist neuer als die unterstützte Struktur. Passenden Programmstand prüfen. | `samuel/adapters/state/sqlite.py:2146` |
| `state_schema_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/adapters/state/sqlite.py:1592` |
| `state_schema_unversioned` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:2141` |
| `state_timestamp_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:207` |
| `state_wal_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/state/sqlite.py:448` |

## Arbeitskopien

Operator vergleicht Workspace-ID, Pfad, Branch, Eigentümer, verfügbaren Platz und bestätigten Head. Vor Bereinigung aktive Zugriffe und noch benötigte Nachweise klären. [Anleitung](cli.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `workspace_base_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/workspace/git.py:668` |
| `workspace_base_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:619` |
| `workspace_branch_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:333` |
| `workspace_capacity_insufficient` | Platz inklusive Reservierungen am Workspace-Dateisystem prüfen. | `samuel/adapters/workspace/git.py:107` |
| `workspace_configuration_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:240` |
| `workspace_discard_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1847` |
| `workspace_discard_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/workspace/git.py:862` |
| `workspace_exists` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/adapters/workspace/git.py:493` |
| `workspace_filesystem_remote` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/workspace/git.py:222` |
| `workspace_filesystem_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/workspace/git.py:145` |
| `workspace_git_command_blocked` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/workspace/git.py:276` |
| `workspace_git_configuration_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/workspace/git.py:283` |
| `workspace_git_environment_unsafe` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/workspace/git.py:202` |
| `workspace_git_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/workspace/git.py:298` |
| `workspace_head_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/workspace/git.py:632` |
| `workspace_head_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:327` |
| `workspace_id_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1828` |
| `workspace_identity_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:535` |
| `workspace_lock_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/adapters/workspace/git.py:197` |
| `workspace_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/workspace/git.py:837` |
| `workspace_not_quarantined` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/workspace/git.py:868` |
| `workspace_owned` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/workspace/git.py:421` |
| `workspace_path_overlap` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/workspace/git.py:545` |
| `workspace_postcondition_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/workspace/git.py:677` |
| `workspace_quarantine_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1838` |
| `workspace_quarantine_capacity` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/workspace/git.py:459` |
| `workspace_reentry_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/workspace/git.py:571` |
| `workspace_reentry_precondition_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/workspace/git.py:584` |
| `workspace_registry_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:80` |
| `workspace_registry_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/workspace/git.py:117` |
| `workspace_repository_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/workspace/git.py:543` |
| `workspace_resume_branch_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/workspace/git.py:784` |
| `workspace_resume_identity_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/workspace/git.py:769` |
| `workspace_resume_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/workspace/git.py:777` |
| `workspace_rollback_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:916` |
| `workspace_state_overlap` | Schutzgrenze am tatsächlichen Pfad oder Ziel prüfen. | `samuel/adapters/workspace/git.py:216` |

## Technische Fortsetzung

Operator liest den Checkpoint, dessen Bindung und den tatsächlichen Remote-Stand. Nur einen angebotenen passenden Schritt fortsetzen und Ergebnis nachlesen. [Anleitung](../workflows/recovery.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `owner_process_missing_without_resume_authority` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/resume/handler.py:675` |
| `resume_abandon_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:2106` |
| `resume_abandon_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/resume/handler.py:578` |
| `resume_authority_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:1311` |
| `resume_base_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1387` |
| `resume_checkpoint_binding_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1323` |
| `resume_checkpoint_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/workflow_recovery.py:340` |
| `resume_checkpoint_key_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:2092` |
| `resume_checkpoint_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/resume/handler.py:216` |
| `resume_checkpoint_not_abandoned` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/resume/handler.py:632` |
| `resume_cleanup_arguments_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:2113` |
| `resume_cleanup_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/resume/handler.py:626` |
| `resume_commit_intent_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1746` |
| `resume_config_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:2065` |
| `resume_contract_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:1355` |
| `resume_coordinator_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/cli.py:2081` |
| `resume_finalization` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/implementation/handler.py:1410` |
| `resume_head_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1727` |
| `resume_index_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1679` |
| `resume_lease_live` | Eine aktive Reservierung schützt den Vorgang. Eigentümer und laufenden Prozess prüfen. | `samuel/slices/implementation/handler.py:310` |
| `resume_policy_or_contract_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1371` |
| `resume_push_intent_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1842` |
| `resume_remote_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1804` |
| `resume_scm_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:1380` |
| `resume_signing_policy_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1398` |
| `resume_workspace_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:479` |
| `resume_worktree_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1588` |
| `technical_finalization_completed` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/core/workflow_recovery.py:547` |
| `terminal_cleanup_reconciled` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/slices/resume/handler.py:263` |
| `verification_checkpoint_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/provider_verification/coordinator.py:277` |
| `verification_checkpoint_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/provider_verification/coordinator.py:272` |
| `verification_request_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/provider_verification/coordinator.py:265` |

## Gitea-Prüflauf

Prüfer gleicht Auftrag, Workflowversion, Laufkennung, Wiederholung, Artefakt und Aktualität ab. Unklare Ausführung vor neuer Beauftragung auflösen. Erst eindeutig zugeordnete Nachweise bewerten. [Anleitung](../overview/external-evidence.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `dispatch_exception` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/workflow_recovery.py:621` |
| `dispatch_not_confirmed` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/provider_verification/coordinator.py:224` |
| `dispatch_outcome_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/provider_verification/coordinator.py:241` |
| `dispatch_reconcile_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/provider_verification/coordinator.py:325` |
| `dispatch_request_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/provider_verification/coordinator.py:479` |
| `execution_provider_disabled` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/slices/pr_gates/handler.py:1286` |
| `external_evidence_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:1260` |
| `gitea_artifact_list_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:319` |
| `gitea_attempt_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:309` |
| `gitea_control_plane_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/gitea/execution_provider.py:303` |
| `gitea_dispatch_response_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:207` |
| `gitea_dispatch_run_id_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/gitea/execution_provider.py:203` |
| `gitea_environment_digest_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:373` |
| `gitea_evidence_archive_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:506` |
| `gitea_evidence_artifact_ambiguous` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/gitea/execution_provider.py:328` |
| `gitea_evidence_artifact_expired` | Zeitraum oder Gültigkeit prüfen. | `samuel/adapters/gitea/execution_provider.py:336` |
| `gitea_evidence_artifact_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:348` |
| `gitea_evidence_contract_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:538` |
| `gitea_evidence_freshness_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:385` |
| `gitea_evidence_integrity_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:551` |
| `gitea_evidence_json_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:528` |
| `gitea_evidence_run_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:359` |
| `gitea_issuer_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:378` |
| `gitea_request_run_ambiguous` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/gitea/execution_provider.py:267` |
| `gitea_run_event_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:452` |
| `gitea_run_identity_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:282` |
| `gitea_run_not_yet_attributable` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/gitea/execution_provider.py:263` |
| `gitea_run_reference_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:421` |
| `gitea_run_request_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:448` |
| `gitea_run_response_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:441` |
| `gitea_run_search_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:246` |
| `gitea_run_temporarily_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/gitea/execution_provider.py:232` |
| `gitea_run_workflow_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:460` |
| `gitea_run_workflow_ref_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:469` |
| `gitea_tool_digest_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:369` |
| `gitea_workflow_content_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:486` |
| `gitea_workflow_digest_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:364` |
| `gitea_workflow_revision_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/gitea/execution_provider.py:477` |

## Externe Verifikation

Prüfer vergleicht Anfrage und externe Antwort mit Repository, Vertrag und Kandidaten-Head. Bei offenem Ergebnis die vorgesehene Abfrage nutzen und Mehrfachausführung vermeiden. [Anleitung](../overview/external-evidence.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `bound_evidence_accepted` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/slices/pr_gates/handler.py:1258` |
| `bound_provider_evidence_pending` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/pr_gates/handler.py:1205` |
| `producer_authority_fields_rejected` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/pr_gates/handler.py:927` |
| `provider_authority_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:1527` |
| `provider_authority_revoked` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/pr_gates/handler.py:1511` |
| `provider_consumer_context_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/resume/handler.py:448` |
| `provider_consumer_context_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/resume/handler.py:432` |
| `provider_consumer_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/resume/handler.py:484` |
| `provider_consumer_result_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/resume/handler.py:490` |
| `provider_criteria_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/provider_verification/coordinator.py:648` |
| `provider_criteria_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:1344` |
| `provider_evidence_consumed` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/slices/resume/handler.py:508` |
| `provider_evidence_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/provider_verification/coordinator.py:285` |
| `provider_evidence_not_ready` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/provider_verification/coordinator.py:445` |
| `provider_evidence_ready` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/slices/provider_verification/coordinator.py:291` |
| `provider_freshness_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/provider_verification/coordinator.py:656` |
| `provider_profile_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:401` |
| `provider_recovery_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/resume/handler.py:415` |
| `provider_recovery_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/resume/handler.py:402` |
| `provider_replay_detected` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/slices/provider_verification/coordinator.py:642` |
| `provider_repository_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/gitea/execution_provider.py:407` |
| `provider_request_binding_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:1381` |
| `provider_request_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:2073` |
| `provider_request_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/provider_verification/coordinator.py:630` |
| `provider_result_unknown` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/provider_verification/coordinator.py:365` |
| `provider_run_pending` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/provider_verification/coordinator.py:372` |
| `provider_subject_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/provider_verification/coordinator.py:634` |

## Git und SCM

Operator prüft Zielrepository, erlaubte Operation, Zugang und genaue Revision. Nach Zeitüberschreitung zuerst die tatsächliche Wirkung im SCM nachlesen. [Anleitung](../operations/diagnostics.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `git_askpass_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/git_transport/http.py:48` |
| `git_auth_config_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/git_transport/http.py:30` |
| `git_commit_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:1706` |
| `git_credential_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/git_transport/http.py:101` |
| `git_operation_not_authorized` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/adapters/git_transport/http.py:84` |
| `git_push_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:1813` |
| `git_remote_not_authorized` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/adapters/git_transport/http.py:67` |
| `git_status_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:1584` |
| `git_timeout` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/git_compare.py:202` |
| `git_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/git_compare.py:200` |
| `immutable_file_read_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/core/ports.py:162` |
| `immutable_revisions_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/core/ports.py:132` |
| `invalid_pr_revision_response` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/gitea/adapter.py:149` |
| `invalid_revision_response` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/gitea/adapter.py:111` |
| `invalid_scm_response` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/pr_gates/handler.py:636` |
| `repository_checkout_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/git_compare.py:101` |
| `scm_adapter_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:366` |
| `unknown_commit` | Der angegebene Commit war nicht auflösbar. | `samuel/adapters/git_compare.py:89` |

## Review, PR und Merge

PR-Verantwortliche prüfen aktuellen Head, Entscheidung, erforderliche CI und Übernahme direkt am Ziel. Bei unklarer Wirkung keine neue Mergeanfrage senden. [Anleitung](../workflows/review.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `auto_merge_disabled` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/slices/review/handler.py:1148` |
| `expected_head_merge_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/core/ports.py:102` |
| `invalid_pr_marker` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/gitea/adapter.py:375` |
| `merge_approval_not_fresh` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/review/handler.py:842` |
| `merge_authority_recheck_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/review/handler.py:875` |
| `merge_authority_state_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/review/handler.py:818` |
| `merge_effect_not_confirmed` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/review/handler.py:791` |
| `merge_intent_missing_after_write` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/review/handler.py:940` |
| `merge_intent_write_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/review/handler.py:928` |
| `merge_postcondition_unreadable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/review/handler.py:711` |
| `merge_previously_confirmed` | Für diese Absicht gibt es bereits eine Bestätigung. Zustand nachlesen. | `samuel/slices/review/handler.py:697` |
| `merge_required_gates_not_bound` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/review/handler.py:851` |
| `merge_review_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/review/handler.py:894` |
| `merge_subject_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/review/handler.py:770` |
| `native_expected_head_merge_unqualified` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/slices/review/handler.py:830` |
| `no_pr_for_blocked_gate_run` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/evaluation/presentation.py:100` |
| `no_progress` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/implementation/llm_loop.py:545` |
| `pr_marker_ambiguous` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/adapters/gitea/adapter.py:399` |
| `pr_reconciliation_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:628` |
| `pr_revision_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:2652` |
| `pr_revision_unverifiable` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/slices/pr_gates/handler.py:2629` |
| `pre_merge_revision_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/review/handler.py:861` |
| `pull_request_lookup_unsupported` | Der gewählte Weg ist nicht unterstützt, deaktiviert oder nicht autorisiert. Zulässigen Weg prüfen. | `samuel/core/ports.py:180` |
| `review_contract_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/review/handler.py:1086` |
| `review_diff_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/review/handler.py:976` |
| `review_provider_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/review/handler.py:995` |
| `review_subject_unbound` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/review/handler.py:969` |

## Freigabe und Planung

Planverantwortliche prüfen die letzte gültige Fassung, Quelle und dauerhafte Annahme. Nur eine zulässige gebundene Entscheidung treffen und Bestätigung nachlesen. [Anleitung](../workflows/plan-approval.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `active_plan_binding_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/api/webhooks.py:791` |
| `active_plan_label_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/api/webhooks.py:765` |
| `active_plan_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:1305` |
| `active_plan_unavailable` | Erreichbarkeit und Rechte prüfen. Auch ein älterer Plan und sein Widerruf können nach einem Versionswechsel unterschiedliche Vertragswerte ergeben. Bei erreichbarem SCM als Operator Plan, Widerruf und Stand sichern und die Zuordnung prüfen lassen. Eine Neuplanung kann ebenfalls scheitern. Kommentare unverändert lassen und keine frühere Freigabe übertragen. | `samuel/core/approval_diagnostics.py:416` |
| `approval_evidence_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/core/approval_diagnostics.py:403` |
| `clarification_request_delivery_pending` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/planning/clarification.py:369` |
| `clarification_request_duplicate` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/slices/planning/clarification.py:222` |
| `clarification_request_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/planning/clarification.py:204` |
| `clarification_source_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/api/webhooks.py:520` |
| `clarification_source_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/acceptance.py:1743` |
| `durable_approval_valid` | Eine dauerhafte menschliche Freigabe für den konkreten Plan wurde verifiziert. | `samuel/core/approval_diagnostics.py:474` |
| `explicit_new_planning_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/workflow_recovery.py:449` |
| `no_plan_found` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/scoring/handler.py:97` |
| `plan_approval_active_plan_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/acceptance.py:1677` |
| `plan_approval_authority_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/acceptance.py:1706` |
| `plan_approval_authority_missing` | Für die aktuelle Planfassung fehlt eine gültige dauerhafte Freigabe. Ein sichtbares Label kann trotzdem vorhanden sein. | `samuel/core/acceptance.py:1701` |
| `plan_approval_authority_persist_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/api/webhooks.py:835` |
| `plan_approval_authority_store_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/watch/handler.py:319` |
| `plan_approval_binding_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/acceptance.py:1466` |
| `plan_approval_lookup_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/core/acceptance.py:1507` |
| `plan_approval_persist_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/core/acceptance.py:1524` |
| `plan_approval_persist_unconfirmed` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/acceptance.py:1530` |
| `plan_approval_replay_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/core/acceptance.py:1549` |
| `plan_approval_revoked_or_superseded` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/acceptance.py:1688` |
| `plan_approval_source_revision_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/acceptance.py:1767` |
| `plan_approval_source_revision_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/core/acceptance.py:1762` |
| `plan_approval_source_stale` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/acceptance.py:1847` |
| `plan_approval_subject_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/acceptance.py:1738` |
| `plan_approval_supplied_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/acceptance.py:1811` |
| `plan_approval_supplied_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/core/acceptance.py:1816` |
| `plan_approval_transport_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/acceptance.py:1420` |
| `plan_prerequisite_missing` | Eine Voraussetzung für die Planung fehlt. | `samuel/core/errors.py:219` |
| `plan_verification_method_unavailable` | Der verlangte Projektprüfweg ist nicht verfügbar. | `samuel/core/errors.py:230` |
| `plan_verification_policy_changed` | Die Prüfmethode weicht von der Planbindung ab. | `samuel/core/errors.py:245` |
| `planning_approval_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:251` |
| `planning_base_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:266` |
| `planning_clarification_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4408` |
| `planning_clarification_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/planning/clarification.py:288` |
| `planning_contract_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:242` |
| `planning_contract_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/workflow_recovery.py:585` |
| `planning_issue_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:264` |
| `planning_repository_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:253` |
| `planning_source_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/planning/handler.py:3017` |
| `planning_source_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/implementation/handler.py:237` |
| `planning_source_scm_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:229` |
| `prompt_binding_mismatch` | Der Promptstand weicht von der Laufbindung ab. | `samuel/llm_configuration.py:95` |
| `waiting_human_approval` | Menschliche Planfreigabe offen. Die aktuelle Planfassung im Issue lesen. | `samuel/core/workflow_recovery.py:577` |

## Prüfgegenstand

Prüfer vergleichen Vertrag, Basis, Head, Identität und Einzelbefund. Eine andere Revision benötigt ihre eigenen Nachweise. Eine Sichtprüfung darf keinen automatischen Fehler übergehen. [Anleitung](../assurance/acceptance.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `acceptance_contract_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:371` |
| `candidate_approval_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:1018` |
| `candidate_authority_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:1330` |
| `candidate_base_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:1000` |
| `candidate_binding_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:1066` |
| `candidate_evidence_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/pr_gates/handler.py:1184` |
| `candidate_file_too_large` | Eine Kandidatendatei überschreitet das Prüflimit. | `samuel/core/errors.py:130` |
| `candidate_head_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/slices/pr_gates/handler.py:945` |
| `candidate_head_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:1006` |
| `candidate_issue_drift` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:994` |
| `candidate_mapping_inactive` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/pr_gates/handler.py:966` |
| `candidate_mapping_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:936` |
| `candidate_repository_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:984` |
| `candidate_result_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/cli.py:928` |
| `candidate_subject_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:1321` |
| `comparison_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:416` |
| `comparison_subject_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:1048` |
| `evaluation_subject_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:400` |
| `invalid_candidate_path` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/git_compare.py:184` |
| `invalid_evaluation_subject` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/pr_gates/handler.py:395` |
| `manual_pending_checkpoint_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/pr_gates/handler.py:2299` |
| `non_utf8_candidate_file` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/git_compare.py:217` |
| `non_utf8_diff` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/git_compare.py:138` |
| `subject_resolution_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/pr_gates/handler.py:1782` |
| `subject_too_large` | Das Diff überschreitet das Größenlimit der Auswertung. | `samuel/core/errors.py:121` |
| `waiting_human_acceptance` | Menschlicher Nachweis am Kandidaten offen. Vertrag und Head vor dem Kommentar prüfen. | `samuel/slices/resume/handler.py:235` |

## Modell und Budget

Operator prüft Aufgabe, Route, Zeitfenster, gewähltes Modell, Reservierung und Verbrauch. Erst nach Klärung und innerhalb der freigegebenen Grenzen fortfahren. [Anleitung](../operations/modellbetrieb.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `budget_exhausted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:170` |
| `llm_provider_unavailable` | Ein Modellaufruf scheiterte. Bei HTTP 402 zuerst Abrechnung und Ausgabenlimit prüfen. | `samuel/slices/planning/handler.py:2501` |
| `llm_response_truncated` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:261` |
| `no_llm` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:232` |
| `no_response` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/cli.py:1152` |
| `token_budget_exhausted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:219` |
| `token_limit` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/implementation/handler.py:989` |
| `workflow_budget_admission_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4048` |
| `workflow_budget_admission_lookup_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/adapters/api/webhooks.py:563` |
| `workflow_budget_admission_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/pr_gates/handler.py:473` |
| `workflow_budget_admission_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/api/webhooks.py:808` |
| `workflow_budget_attempt_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4207` |
| `workflow_budget_attempt_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/state/sqlite.py:4298` |
| `workflow_budget_attempt_transition_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4277` |
| `workflow_budget_bound_exceeded` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:4323` |
| `workflow_budget_plan_binding_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4106` |
| `workflow_budget_usage_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/adapters/state/sqlite.py:4287` |
| `workflow_token_budget_exhausted` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:4242` |

## Einrichtung und Projekt

Admin vergleicht Konfiguration, Checkout, Betriebsmodus und wirksame Änderungen. Bei unvollständiger Speicherung aktuellen Stand neu lesen und Projektprüfung kontrollieren. [Anleitung](../getting-started/setup.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `configuration` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:3612` |
| `configuration_busy` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/adapters/api/rest.py:42` |
| `configuration_conflict` | Bestehenden Eintrag und die ursprüngliche Ausführung vor Wiederholung prüfen. | `samuel/slices/dashboard/handler.py:318` |
| `configuration_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/dashboard/handler.py:326` |
| `configuration_frozen` | Änderung ist im aktuellen Betriebszustand gesperrt. Vorgesehenen Einrichtungsweg prüfen. | `samuel/server.py:4906` |
| `configuration_partial_persistence` | Möglicherweise sind nur Teile gespeichert. Werte vor einem neuen Versuch zurücklesen. | `samuel/slices/dashboard/handler.py:952` |
| `project_binding_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/project_binding.py:351` |
| `project_configuration_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/project_binding.py:313` |
| `project_origin_invalid` | Der gemeldete Wert oder Bezug ist nicht verwertbar. Erwartung und Ist vergleichen. | `samuel/core/git_remote.py:41` |
| `project_root_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/project_binding.py:205` |
| `project_source_identity_changed` | Identität des eingebundenen Verzeichnisses weicht ab. Originalvolume und Bindung prüfen. | `samuel/core/project_binding.py:236` |
| `project_source_observed` | Diese Teilbestätigung gilt nur für die genannte Operation. Weitere Voraussetzungen getrennt prüfen. | `samuel/core/project_binding.py:335` |
| `project_start_pending` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/setup/handler.py:311` |
| `signed_webhook_authority_transport_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/adapters/api/webhooks.py:860` |
| `signing_not_configured` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/cli.py:1008` |
| `source_binding_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `tools/control_matrix.py:478` |

## Ablauf und weitere Rückgaben

Operator liest den vollständigen Kontext, den letzten bestätigten Schritt und die angebotene nächste Aktion. Bei unklarer Zuordnung keine weitere Wirkung auslösen. [Anleitung](../workflows/stopp.md)

| Kennung | Prüfhinweis | Fundstelle |
| --- | --- | --- |
| `attempt_finished_or_unresolved` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/workflow_recovery.py:436` |
| `audit_logs_missing` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/cli.py:1026` |
| `below_min` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/quality_params.py:64` |
| `binding_unresolvable` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `tools/wiki.py:222` |
| `branch_rebase_required` | Der Branch ist gegenüber der Basis zurückgefallen. | `samuel/core/errors.py:180` |
| `branch_setup_failed` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:1025` |
| `context_insufficient` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/implementation/handler.py:747` |
| `diff_secret_scan` | Die Prüfung auf vertrauliche Werte meldet einen Befund. | `samuel/core/errors.py:308` |
| `disabled` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:118` |
| `healing_candidate_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/implementation/handler.py:689` |
| `healing_evaluation_subject_changed` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/slices/implementation/handler.py:1572` |
| `implementation_process_aborted` | Ersten Einzelbefund untersuchen und gegebenenfalls bereits ausgeführte Teilschritte klären. | `samuel/slices/implementation/handler.py:608` |
| `invalid_issue` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/workflow_recovery.py:626` |
| `invalid_response` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/dashboard/handler.py:690` |
| `iteration_cap` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:138` |
| `legacy_failure_requires_new_planning` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/workflow_recovery.py:418` |
| `new_request_requires_request_action` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/cli.py:913` |
| `no_improvement` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/healing/handler.py:202` |
| `no_parseable_patches` | Es liegt keine anwendbare Änderung aus der Modellantwort vor. | `samuel/core/errors.py:274` |
| `no_scm` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/scoring/handler.py:91` |
| `no_scores_provided` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/evaluation/handler.py:168` |
| `observation` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/adapters/state/sqlite.py:3026` |
| `operator_reason_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/workflow_recovery.py:827` |
| `presentation_busy` | Offenen Vorgang und zuständige Rolle prüfen. Keine Parallelaktion starten. | `samuel/slices/evaluation/presentation.py:113` |
| `primary_page_unresolved` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `tools/wiki.py:243` |
| `repository_or_issue_binding_mismatch` | Der Bezug weicht ab oder kann veraltet sein. Beide Stände vergleichen. | `samuel/adapters/api/webhooks.py:738` |
| `retired_attempt` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/workflow_recovery.py:278` |
| `score_or_scm_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/slices/evaluation/presentation.py:110` |
| `score_too_low` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/slices/planning/handler.py:3548` |
| `self_mode_no_progress` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/slices/implementation/handler.py:968` |
| `transport_unavailable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/llm/provider_errors.py:90` |
| `unknown_size` | Die Bestätigung ist offen. Wirkung an der Quelle nachlesen. | `samuel/core/quality_params.py:56` |
| `unreachable` | Der Zugriff oder die Auswertung ist nicht gesichert. Erreichbarkeit und Rechte prüfen. | `samuel/adapters/llm/claude.py:123` |
| `unsupported_recovery_action` | Den Grund im Zusammenhang mit der angegebenen Operation lesen. | `samuel/core/workflow_recovery.py:825` |
| `workflow_recovery_required` | Die genannte Voraussetzung oder Bestätigung fehlt. Verfügbarkeit und Bindung prüfen. | `samuel/core/workflow_recovery.py:278` |
