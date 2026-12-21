# Dokumentarchiv

Dieses Verzeichnis enthält bewusst versionierte historische Projektunterlagen.
Archivdateien sind Momentaufnahmen und weder Runtime-Spezifikation noch aktuelle
Issue-, Betriebs- oder Release-Authority. Sie werden nicht nachträglich an den
heutigen Code angepasst.

## Ablagegrenze

Eine Datei gehört nur dann in dieses versionierte Archiv, wenn ihr historischer
Entscheidungs- oder Nachweiswert auch für andere Checkouts dauerhaft erhalten
bleiben soll. Vor dem Verschieben eines bislang aktiven Dokuments müssen seine
Referenzen und sein Eintrag in
[`docs/capabilities/document-contract.json`](../capabilities/document-contract.json)
im selben Change bereinigt werden.

Nicht in das Repository gehören dagegen:

- lokale Exporte von Gitea-Issues oder Kommentaren; Live-Gitea bleibt Authority,
- Issue-Entwürfe, sobald ihr Inhalt im echten Issue vorhanden ist,
- workstationbezogene Audits und Übergaben ohne dauerhafte
  Architekturentscheidung,
- private Netzwerkdetails, lokale Evidence, Tokens oder Konfiguration,
- Demo-/D0-Provisionierung; sie gehört zur getrennten Referenzinfrastruktur
  beziehungsweise zum eigenständigen Demo-Projekt.

Solche Dateien werden außerhalb des Produktrepositories lokal archiviert oder
nach einer gesonderten, bereinigten Prüfung bewusst als historisches Dokument
aufgenommen. Sie dürfen nicht allein zur Beseitigung eines unübersichtlichen
Root-Verzeichnisses in Git übernommen werden.

## Kanonische aktuelle Quellen

- Laufzeit-Iststand: [`docs/RUNTIME_REFERENCE.md`](../RUNTIME_REFERENCE.md)
- Capability- und Wirksamkeitsstand: [`docs/CAPABILITY_MATRIX.md`](../CAPABILITY_MATRIX.md)
- angenommene Entscheidungen: [`docs/adr/README.md`](../adr/README.md)
- aktive Betriebsregeln: [`docs/OPERATING_RULES.md`](../OPERATING_RULES.md)
- Live-Arbeit und Kommentare: Gitea-Issues

Die vorhandenen `HANDOVER_*`-, Phasen-, Gap- und Memo-Dateien bleiben daher
lesbare Historie; ihre Aussagen werden nicht als aktueller Produktstand zitiert.

## Datierter Produktstatus

[Produktstatus vor der Leserbereinigung vom 11.10.2026](CURRENT_PRODUCT_STATUS_2026-10-11.md)
erhält frühere Installations-, Release-, Candidate- und Abnahmenachweise. Der
aktuelle Status verweist mit erhaltenen Ankern hierher; frühere offene Issues
sind kein gegenwärtiger Arbeitsauftrag.

## Frühere Release- und Qualificationabschnitte

- [INSTALL.md](reader-history-2026-10-11/INSTALL.md) — ursprünglicher Aussagebestand, aktive Verfahren separat.
- [VERSIONING.md](reader-history-2026-10-11/VERSIONING.md) — ursprünglicher Aussagebestand, aktive Verfahren separat.
- [CONTAINER_RELEASE_OPERATIONS.md](reader-history-2026-10-11/CONTAINER_RELEASE_OPERATIONS.md) — ursprünglicher Aussagebestand, aktive Verfahren separat.
- [TEST_AND_QUALIFICATION_RUNBOOK.md](reader-history-2026-10-11/TEST_AND_QUALIFICATION_RUNBOOK.md) — ursprünglicher Aussagebestand, aktive Verfahren separat.

## Historische Arbeitszuordnungen

- [ISSUE_IMPLEMENTATION_MATRIX.md](reader-history-2026-10-11/ISSUE_IMPLEMENTATION_MATRIX.md) — frühere Tabellen, Statuswerte und gebundene Nachweise.
- [ISSUE_WORKSTREAM_MAP.md](reader-history-2026-10-11/ISSUE_WORKSTREAM_MAP.md) — frühere Tabellen, Statuswerte und gebundene Nachweise.

## Frühere Architekturentwürfe

- [Architekturstand vor kontrollierter Archivverlagerung](reader-history-2026-10-11/SAMUEL_ARCHITECTURE_V2.1.md) — vollständiger Aussagebestand einschließlich damaliger Korrekturgrenzen; aktive Fachreferenz separat.
