# Öffentlicher Quellstand für v2.0.0a60

Diese Alpha stammt vom integrierten Produktcommit `c65d567aab14c92c928bd576d02822f3489209cf`. Das öffentliche Repository enthält einen eigenständigen Quellstand. Das signierte Release-Manifest nennt den öffentlichen Commit und den Digest des zugehörigen Docker-Images für Linux/amd64.

[Installation](docs/INSTALL.md) · [Handbuch](documentation-draft/de/index.md) · [GitHub-Release](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a60)

### Documentation acceptance

Die [Versionsübersicht](docs/VERSIONING.md) trennt Veröffentlichung und Funktionsabnahme. Die automatisierten Prüfungen der integrierten Quellen umfassen unter anderem `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .` und `.venv/bin/python -m pytest tests/ samuel/ -q`. Einige Tests benötigen eine eigene Testinstanz und konfigurierte Zugänge.

Die öffentliche Fassung verwendet Beispieladressen und Beispielnamen. Die privaten Arbeitshilfen und die interne Versionsgeschichte fehlen. Die Dokumentationsprüfung bezieht sich hier auf diese Seite und die Regeln für den Dateiexport. Die [Projektbeschreibung](documentation-draft/de/projektentwicklung/index.md) erklärt, wie eine Änderung zur Veröffentlichung gelangt.

### Fachliche Bilder und Diagramme

Abbildungen mit einem älteren Stand zeigen den damals geprüften Zustand. Für den Einstieg in diese Version gelten die Anleitung und die Hinweise im Release. Die Abbildungen im Handbuch sind auch im entpackten ZIP verfügbar.
