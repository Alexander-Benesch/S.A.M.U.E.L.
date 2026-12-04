# Entwicklungsumgebung für Produktadapter

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Entwicklungsumgebung für Produktadapter**
<!-- /Pfadanzeige -->

Ein Beitrag beginnt beim betroffenen Verhalten. Ein geänderter Übergang kann Folgen für die Bedienung und die Nachweisführung haben, auch wenn ein API-Pfad denselben Namen behält.

Bis zur ersten stabilen Version darf eine Änderung die Kompatibilität mit früheren Versionen brechen. Bei einer ausstehenden Abnahme zuerst den betroffenen heutigen Anwendungsfall prüfen. Wurde er abgelöst, die Änderung im Issue belegen. Das gilt auch für Legacy-Pfade. [Kompatibilität vor der ersten stabilen Version](../operations/quellen/versioning.md#kompatibilität-vor-der-ersten-stabilen-version)

## Lokale Umgebung

Im Produktcheckout mit Python ab 3.12 die Entwicklungsabhängigkeiten installieren:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Den betroffenen Slice und seine Tests über das [Architekturkapitel](architecture.md) bestimmen. Den tatsächlichen Einstieg durchlaufen, etwa eine öffentliche CLI, den zuständigen HTTP-Endpunkt oder ein verarbeitetes SCM-Ereignis. Bei einer Änderung an einem Kontrollpfad auch prüfen, wann eine Entscheidung verweigert wird.

## Änderung prüfen und reviewen

```bash
.venv/bin/python -m pytest tests/ samuel/ -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

Für einen Modelladapter die [Adapter- und Factory-Tests](model-provider.md) zusätzlich gezielt ausführen. Für eine neue Prüffunktion den Ablehnungsfall und fehlende Eingaben mitprüfen.

Mit der eingerichteten Umgebung den [Datenvertrag für Dokumentationsconsumer lokal erproben](extensions.md#datenvertrag-lokal-erproben).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#entwicklungsumgebung-für-produktadapter) |
