# Öffentlicher Quellstand für v2.0.0a61

Die Alpha enthält den Produktstand aus dem integrierten Commit `ff288717cd531bec0dc2c79e90e092b5cbf00639`. Der [öffentliche Tag](https://github.com/Alexander-Benesch/S.A.M.U.E.L./tree/v2.0.0a61) und das signierte Manifest benennen die veröffentlichte Revision. Das Manifest enthält den Docker-Digest für Linux/amd64. Der Hauptzweig kann nach dem Release um die Installationsnachweise ergänzt werden.

[Installation](docs/INSTALL.md) · [Handbuch](documentation-draft/de/index.md) · [GitHub-Release](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61)

### Documentation acceptance

Die [Versionsübersicht](docs/VERSIONING.md) trennt Veröffentlichung und Funktionsabnahme. Die automatisierten Prüfungen der integrierten Quellen umfassen unter anderem `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .` und `.venv/bin/python -m pytest tests/ samuel/ -q`. Einige Tests benötigen eine eigene Testinstanz und konfigurierte Zugänge.

Die öffentliche Fassung verwendet Beispieladressen und Beispielnamen. Die privaten Arbeitshilfen und die interne Versionsgeschichte fehlen. Die Dokumentationsprüfung bezieht sich hier auf diese Seite und die Regeln für den Dateiexport. Die [Projektbeschreibung](documentation-draft/de/projektentwicklung/index.md) erklärt, wie eine Änderung zur Veröffentlichung gelangt.

### Fachliche Bilder und Diagramme

Abbildungen mit einem älteren Stand zeigen den damals geprüften Zustand. Für den Einstieg in diese Version gelten die Anleitung und die Hinweise im Release. Die Abbildungen im Handbuch sind auch im entpackten ZIP verfügbar.
