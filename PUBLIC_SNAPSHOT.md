# Öffentlicher Quellstand für v2.0.0a61

Die Alpha stammt aus dem integrierten Commit `ff288717cd531bec0dc2c79e90e092b5cbf00639`. Das [öffentliche Tag](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/v2.0.0a61) bezeichnet die bereinigte Release-Revision [`fdb74e592f6d94f9d300d54e5724656d3ddbf56c`](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/fdb74e592f6d94f9d300d54e5724656d3ddbf56c). Dieser Hauptzweig enthält zusätzlich die geprüften Installationshinweise aus dem integrierten Stand `87f903a0fdf9f7459cd22874d3949d78f4b9762e`. Alle 13 Release-Dateien wurden auf beiden Plattformen verglichen. [Installationsnachweis und Grenzen](docs/CONTAINER_RELEASE_OPERATIONS.md#release-für-eine-neue-testinstallation)

Der aktuelle Hauptzweig entspricht dem integrierten Stand `e07233cab55763503f4165fdf25db7339ea94af3`. Der Test für Diagnosewarnungen verwendet jetzt einen neutralen Beispielwert und prüft zusätzlich, ob beim Lesen des Journals Einträge fehlen. Die zugehörigen Quellenverweise wurden aktualisiert. Anwendung und Release-Pakete bleiben unverändert.

[Installation](docs/INSTALL.md) · [Handbuch](documentation-draft/de/index.md) · [GitHub-Release](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61)

### Documentation acceptance

Die [Versionsübersicht](docs/VERSIONING.md) trennt Veröffentlichung und Funktionsabnahme. Die automatisierten Prüfungen der integrierten Quellen umfassen unter anderem `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .` und `.venv/bin/python -m pytest tests/ samuel/ -q`. Einige Tests benötigen eine eigene Testinstanz und konfigurierte Zugänge.

Die öffentliche Fassung verwendet Beispieladressen und Beispielnamen. Die privaten Arbeitshilfen und die interne Versionsgeschichte fehlen. Die Dokumentationsprüfung bezieht sich hier auf diese Seite und die Regeln für den Dateiexport. Die [Projektbeschreibung](documentation-draft/de/projektentwicklung/index.md) erklärt, wie eine Änderung zur Veröffentlichung gelangt.

### Fachliche Bilder und Diagramme

Abbildungen mit einem älteren Stand zeigen den damals geprüften Zustand. Für den Einstieg in diese Version gelten die Anleitung und die Hinweise im Release. Die Abbildungen im Handbuch sind auch im entpackten ZIP verfügbar.
