# Sicherheitsbefunde, externe Scanner und Compliance

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Prüfungen und Nachweise](index.md) → **Sicherheitsbefunde, externe Scanner und Compliance**
<!-- /Pfadanzeige -->

Für eine Sicherheitsentscheidung zählt der Prüfumfang. Eine bestandene Syntaxprüfung, ein grüner externer Job und eine begutachtete Schwachstellenmeldung liefern unterschiedliche Informationen.

## Eigene Prüfungen und externe Befunde

Der Python-AST unterstützt Struktur- und Syntaxprüfungen, der Diff-Secret-Scan untersucht hinzugefügte Zeilen auf definierte Muster, der Pfadprüfer erkennt konfigurierte Risikopfade. Für darüber hinausgehende SAST-Analysen verwendet das Projekt seinen Fachscanner. In der Gitea-CI können Status, Lauf und Commit über den lesenden Anschluss zugeordnet werden. Einzelbefunde und Triage bleiben im Scanner. Ein erforderlicher nativer CI-Check wirkt am Mergepunkt des SCM.

Im Beispiel der Bibliotheksmigration kann ein berechtigter Prüfer ein vereinbartes manuelles Sicherheitskriterium nach Durchsicht des Originalberichts am passenden Vertrag und Commit bestätigen. Ein universeller Import von Scannerbefunden oder SARIF besteht nicht. [Externe Prüfwege](../development/integrations.md)

## SARIF, OWASP und Frameworks

Drei Fragen führen hier zu unterschiedlichen Unterlagen.

- **Welcher Befund liegt vor?** Ausgewählte Sicherheitsereignisse lassen sich als SARIF-Datei ausgeben. Für die Untersuchung zählen das ursprüngliche Ereignis, sein Fundort und der zugehörige Lauf. Der nächste Abschnitt zeigt, wie man den Befund in der Datei findet.
- **Welches Risiko betrifft er?** Eine OWASP-Kennung ordnet das Ereignis einer Risikokategorie zu. Ob im geprüften Code tatsächlich eine Schwachstelle vorliegt, beurteilt die zuständige Person am konkreten Befund und gegebenenfalls im Originalbericht des Scanners.
- **Wofür kann der Nachweis herangezogen werden?** In *Compliance* stehen die konfigurierte Risikoklasse und die technischen Zuordnungen, etwa zu AI Act, CRA oder DSGVO (GDPR). Zu einer Zuordnung gehören die Nachweiskennung, die Mappingversion und der Geltungsbereich. Die Verantwortlichen klären, welche Anforderungen auf den Einsatz zutreffen und welche organisatorischen Belege noch fehlen. [Mappingvertrag](quellen/compliance-framework-mappings.md) · [Gate-Zuordnungen](quellen/gate-compliance-matrix.md)

Wenn im Prüfbericht bereits eine Kennung steht, führt das [Verzeichnis der ausgelieferten Mappingkennungen](quellen/compliance-framework-mappings.md#eine-kennung-aus-dem-prüfbericht-nachschlagen) von dieser Kennung zum technischen Ereignis.

## Eine SARIF-Datei für die Auswertung bereitstellen

SARIF (*Static Analysis Results Interchange Format*) ist hier ein **laufend geschriebener Befundexport**. Mit Leserechten auf das Logverzeichnis der betreffenden Installation lässt sich die Datei nach einem Lauf auswerten.

1. **Zielpfad ermitteln.** In der wirksamen `audit.json` den Eintrag mit `"type": "sarif"` unter `sinks` lesen. Die Repositoryvorgabe in `config/audit.json` ist `data/logs/findings.sarif`. Die lokale Releaseinstallation richtet den Pfad unter ihrem Datenverzeichnis als `logs/findings.sarif` ein. Bei einem Container den zugehörigen eingebundenen Datenspeicher verwenden. Der parallele JSONL-Eintrag bezeichnet das ausführlichere Ereignisprotokoll.
2. **Lauf und Ereignis zuordnen.** Der beim Prozessstart konfigurierte Writer ergänzt die Datei bei einem neuen Ereignis mit OWASP-Kennung oder einem unterstützten Typ wie `GateFailed` oder `TamperDetected`. Ein Lauf ohne passenden Eintrag kann ohne neue Datei oder ohne zusätzlichen Befund enden. Die Ausgabe sammelt Befunde mehrerer Läufe.
3. **Datei lesen.** Im folgenden Beispiel für Bash den tatsächlich ermittelten Pfad eingeben. Der Befehl zeigt Version, Regelkennung, Issue und Korrelationskennung. Fehlende Zuordnungsfelder bleiben leer.

```bash
read -r -p 'Pfad zur findings.sarif: ' sarif_datei
python3 - "$sarif_datei" <<'PYTHON'
import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("SARIF", report["version"])
for run in report["runs"]:
    for finding in run.get("results", []):
        props = finding.get("properties", {})
        print(finding["ruleId"], props.get("issue", ""), props.get("correlation_id", ""))
PYTHON
```

4. **Befund übergeben.** Die Datei kann von einem SARIF-2.1.0-Leser geöffnet werden. `message.text` beschreibt den Befund, `locations` enthält die übermittelten Dateipfade, sofern vorhanden. Vor der Weitergabe prüfen, welche Aufträge und Pfade die gemeinsame Datei enthält. Für die Entscheidung über einen einzelnen PR den Befund mit seinem Lauf und dem gebundenen Kandidatennachweis vergleichen.

Fehlt bei einem erwarteten Befund die Ausgabe, den wirksamen Sink, den Prozesspfad und die Schreibrechte prüfen. Ein Schreibfehler erscheint im Laufzeitlog als `SARIF write failed`. Der SARIF-Writer wertet neue Ereignisse aus. Für eine historische Rekonstruktion steht die vorhandene Auditspur zur Verfügung. Die Ausgaberegeln liegen in `samuel/adapters/audit/sarif.py`, die Verdrahtung in `samuel/core/bootstrap.py`.

## Personenbezogene Daten und Geheimnisse

Konfigurierte PII-Filter können bekannte Muster vor einer Modellübermittlung ersetzen. Auditredaktion erfasst unterstützte Zeichenketten und bekannte Geheimnismuster. Wo Provider Daten erhalten, bleiben deren Verarbeitung und die gewählte Konfiguration gesondert zu bewerten. Für die [Bedienung von Attribution und Aufbewahrung](../operations/privacy.md) zunächst die wirksame Konfiguration ermitteln und die Retention per Dry-Run prüfen. Die ausgelieferten Kategorien sind berichtend. Ein Umschreiben gesicherter Protokolle würde ihre Integritätskette verändern. [Datenschutzreferenz](quellen/dsgvo-vvt.md) · [Schutzgrenzen im Betrieb](quellen/security.md)

[Eine OWASP-Zuordnung im Produkt anpassen und testen](../development/owasp.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#sicherheitsbefunde-externe-scanner-und-compliance) |
