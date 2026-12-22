# Entwicklungsumgebung für Produktadapter

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Entwicklungsumgebung für Produktadapter**
<!-- /Pfadanzeige -->

Ein Beitrag beginnt beim betroffenen Verhalten. Ein geänderter Übergang kann Folgen für die Bedienung und die Nachweisführung haben, auch wenn ein API-Pfad denselben Namen behält.

Vor der ersten stabilen Version können sich Schnittstellen und Datenformate ändern. [Kompatibilität](../operations/quellen/versioning.md#kompatibilität-vor-der-ersten-stabilen-version)

## Lokale Umgebung

Im Produktcheckout mit Python ab 3.12 die Entwicklungsabhängigkeiten installieren:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Den betroffenen Slice und seine Tests über das [Architekturkapitel](architecture.md) bestimmen. Den tatsächlichen Einstieg durchlaufen, etwa eine öffentliche CLI, den zuständigen HTTP-Endpunkt oder ein verarbeitetes SCM-Ereignis. Bei einer Änderung an einem Kontrollpfad auch prüfen, wann eine Entscheidung verweigert wird.

## Adapter lokal prüfen

Am Beispiel eines Modelladapters zeigen die [Adapter- und Factory-Tests](model-provider.md),
wie eine geeignete Antwort und der Ausfall des Anbieters unterschieden werden.

Mit der eingerichteten Umgebung den [Datenvertrag für Dokumentationsconsumer lokal erproben](extensions.md#datenvertrag-lokal-erproben).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#entwicklungsumgebung-für-produktadapter) |
