# Adapter, Dokumentationsconsumer und Benachrichtigungen

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Integrieren und entwickeln](index.md) → **Adapter, Dokumentationsconsumer und Benachrichtigungen**
<!-- /Pfadanzeige -->

Ein externer Consumer kann einen präzise beschriebenen Datenauftrag übernehmen. Für Adapter innerhalb des Produkts, ausgehende Benachrichtigungen und die kontrollierte Ausgabe von Dokumentation gelten jeweils eigene Schnittstellen.

## Statische Dokumentclaims liefern

1. Capability und Version im Manifest angeben. Der öffentliche Vertrag `documentation.static_claims` verwendet dateibasiertes JSON und den informativen Effekt `advisory`. Die Claimfamilie `documentation.inventory.v1` beschreibt festgelegte Markdown-Dateien.
2. Mit `samuel-documentation prepare` Request und Policy für den exakten Commit vorbereiten. Der externe Consumer liest die dort gebundenen Git-Objekte und meldet Pfad, Größe und Digest für jede erwartete Datei.
3. Mit `samuel-documentation validate` die Bindung von Request, Resultat, Tool, Policy und tatsächlich vorliegenden Dokumentbytes prüfen. Die Prüfung kann zum Beispiel eine fehlende Datei oder einen abweichenden Checkout feststellen.
4. Unter **Settings → Documentation Extension** den gespeicherten und den wirksamen Zustand vergleichen. Der Schalter steuert die Statusprüfung. Consumerbetrieb und eine ausdrücklich ausgelöste Wiki-Publikation haben eigene Voraussetzungen.

`samuel-extension validate-manifest`, `status` und `validate-result` stellen die Vertragsprüfungen separat bereit. Die Schemas definieren die zulässigen JSON-Felder, Digests, Größen und Berechtigungen. Ein erfolgreich validiertes Inventar belegt die angegebenen Dokumentbytes. Die inhaltliche Richtigkeit einer Freitextaussage verlangt eine eigene Prüfung. [Vollständiger Datenvertrag und Beispiele](quellen/extension-contract.md) · [Felder und JSON-Schemas](quellen/extension-contract.md)

### Einen Dokumentationsauftrag bis zur Quittung durchspielen

Ein Integrator möchte feststellen, welche Fassung einer Betriebsanleitung er in ein Inventar übernommen hat. Für einen kleinen Probelauf genügt ein temporäres Git-Repository mit einer README. Der Consumer erhält den Auftrag als Datei. Er liest genau die Git-Blobs der vereinbarten Revision und liefert eine Ergebnisdatei zurück. Die Quittung entsteht erst im letzten Schritt, wenn der Integrator die geprüfte Projektion in ein eigenes Zielrepository schreiben lässt.

**Voraussetzungen.** Bash, Git und eine aktivierte Python-Umgebung mit installiertem S.A.M.U.E.L. (`python` und `samuel-documentation` aus derselben Umgebung). Die folgenden Blöcke nacheinander in derselben Shell ausführen. Das Beispiel bleibt lokal.

**1. Eine Quelle und den Consumer anlegen.**

```bash
demo=$(mktemp -d)
quelle="$demo/quelle"
austausch="$demo/austausch"
git init -q -b main "$quelle"
cd "$quelle"
printf '# Betrieb\n\nHier steht die Betriebsanleitung.\n' > README.md
cat > consumer.py <<'PYTHON'
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from samuel.extensions import (
    ArtifactReference, ExtensionResult, contract_digest,
    load_extension_request, verify_artifact_reference,
)

ordner = Path(sys.argv[1])
auftrag = load_extension_request(ordner / "request.json")
verify_artifact_reference(ordner, auftrag.input_artifact)
policy = json.loads((ordner / auftrag.input_artifact.path).read_bytes())

def digest(daten):
    return "sha256:" + hashlib.sha256(daten).hexdigest()

dokumente = []
for pfad in policy["documents"]:
    inhalt = subprocess.check_output(
        ["git", "cat-file", "blob", f"{auftrag.subject.head_sha}:{pfad}"]
    )
    dokumente.append({"path": pfad, "digest": digest(inhalt),
                      "size_bytes": len(inhalt), "media_type": "text/markdown"})

claims = {"schema": "samuel-documentation-inventory-claims.v1",
          "subject": auftrag.subject.model_dump(), "policy_digest": auftrag.policy_digest,
          "consumer_id": policy["consumer"]["consumer_id"],
          "tool_digest": policy["consumer"]["tool_digest"], "documents": dokumente}
daten = json.dumps(claims, ensure_ascii=False).encode("utf-8")
(ordner / "claims.json").write_bytes(daten)
ergebnis = ExtensionResult(
    schema="samuel-extension-result.v1", capability_id=auftrag.capability_id,
    contract_version=auftrag.contract_version, request_id=auftrag.request_id,
    request_digest=contract_digest(auftrag), subject=auftrag.subject,
    claim_family=auftrag.claim_family, effect=auftrag.effect, status="passed",
    output_artifact=ArtifactReference(path="claims.json", digest=digest(daten),
                                     size_bytes=len(daten), media_type="application/json"),
)
(ordner / "result.json").write_text(ergebnis.model_dump_json(by_alias=True), encoding="utf-8")
PYTHON
```

**2. Festlegen, welche Dokumente zum Inventar gehören.** Die Policy bindet den Consumer über den Hash seiner tatsächlichen Datei. Das Feld `documents` nennt jeden erwarteten Dokumentpfad. Erst nach dem Commit den Auftrag erzeugen, damit auch die Policy und der Consumer zum selben Git-Stand gehören.

```bash
python - <<'PYTHON'
import hashlib
import json
from pathlib import Path

tool = Path("consumer.py")
policy = {
    "schema": "samuel-documentation-inventory-policy.v1",
    "repository": "beispiel/handbuch",
    "consumer": {"consumer_id": "beispiel.inventar", "path": tool.name,
                 "tool_digest": "sha256:" + hashlib.sha256(tool.read_bytes()).hexdigest()},
    "documents": ["README.md"],
}
Path("policy.json").write_text(json.dumps(policy), encoding="utf-8")
PYTHON
git add README.md consumer.py policy.json
git -c user.name=Handbuch -c user.email=handbuch@example.invalid commit -qm Inventarbeispiel
samuel-documentation prepare --repository-root "$quelle" --repository beispiel/handbuch \
  --policy policy.json --exchange-root "$austausch" --request-id inventar-1
```

**3. Antwort erzeugen und unabhängig prüfen.** `request.json` enthält den Commit in `subject.head_sha` und die Referenz auf die übergebene Policy in `input_artifact`. Der Consumer bindet seine Antwort über `request_digest` an den kanonischen Auftrag. Mit `output_artifact` gibt er Pfad, Größe, Medientyp und Hash der tatsächlichen Claims-Datei an.

```bash
python consumer.py "$austausch"
samuel-documentation validate --repository-root "$quelle" --exchange-root "$austausch" \
  --request "$austausch/request.json" --result "$austausch/result.json"
```

Erwartet werden `valid: true`, `document_count: 1` und der Commit des Beispiels. Fehlt ein vereinbartes Dokument oder stimmen Bytes und Digest nicht überein, meldet die Prüfung den Fehler. Die Claims sind eine Inventaraussage über diesen Stand.

**4. In ein leeres lokales Ziel schreiben und die Quittung lesen.** Die URL-Vorlage dient hier nur der Gestaltung der Quelllinks im erzeugten Text. Git schreibt ausschließlich in das lokale Bare-Repository.

```bash
git init -q --bare -b main "$demo/inventar.git"
samuel-documentation publish --repository-root "$quelle" --exchange-root "$austausch" \
  --request "$austausch/request.json" --result "$austausch/result.json" \
  --remote "$demo/inventar.git" --branch main \
  --source-url-template 'https://scm.example.invalid/beispiel/handbuch/src/commit/{head_sha}/{path}' \
  --receipt "$demo/quittung.json"
python -m json.tool "$demo/quittung.json"
git --git-dir="$demo/inventar.git" rev-parse refs/heads/main
```

In der Quittung bezeichnet `source_head_sha` den gelesenen Quellstand und `target_commit` den veröffentlichten Stand im Ziel. Letzterer muss mit der Ausgabe von `git rev-parse` übereinstimmen. `published_files` nennt die projizierten Dateien. Ein identischer Wiederholungsaufruf meldet den unveränderten Stand. [Pflichtargumente und Übernahme eines bestehenden Ziels](../reference/cli.md#eine-geprüfte-dokumentationsprojektion-schreiben)

## Produktadapter und ausgehende Nachrichten

Modellanbieter, SCM, Gates und Codeanalyse haben fachlich spezialisierte Anschlüsse. Für Änderungen im Produkt zuerst den bestehenden Port und die tatsächliche Registrierung prüfen. Interne Module sind keine öffentliche Consumer-API. Bei einem Modelladapter betreffen Fehler und Herkunft auch das [Routing](../overview/llm-routing.md), bei einem Prüfer die [Wirkung im jeweiligen Profil](../assurance/gates.md).

## Einen Modellanbieter einbinden

Der [Entwicklungsweg für einen Modellanbieter](model-provider.md) führt vom internen Port über die Registrierung bis zu Adaptertests und Laufnachweis.

## Einen Prüfadapter ergänzen

1. Den Prüfgegenstand bestimmen. Für den PR-Prüflauf implementiert ein Produktadapter `IExternalGate.run(context)`. Der Kontext enthält unter anderem Issue, Branch, geänderte Dateien und Diff. Als Vorlage dient der Adapter für Geheimnismuster (`samuel/slices/security/gate.py`).
2. Einen `GateResult` mit Prüfkennung, Ergebnis und verständlichem Grund zurückgeben. Ausführungsstatus, Entscheidungsbefugnis und Bezug zum geprüften Kandidaten beim bestehenden Adapter vergleichen. Fehlende Eingaben und Fehler als eigene Fälle behandeln. Ein technischer Fehler darf keine erfolgreiche Prüfung vortäuschen.
3. Den Adapter beim Aufbau der Prüfkette in `samuel/core/bootstrap.py` hinzufügen. Die Wirkung im aktiven Profil separat prüfen. Für dateibezogene Qualitätsprüfungen verwendet das Produkt hingegen `IQualityCheck.run(file, content, skeleton)`. Die Qualitätsregistry (`samuel/adapters/quality/registry.py`) ordnet bekannte Prüftypen Dateiendungen zu. Unbekannte Namen in `hooks.json` lösen einen Konfigurationsfehler aus.
4. Einen passenden und einen abweichenden Kandidaten sowie fehlende Eingaben testen. Im Handler-Test kontrollieren, welches Ergebnis der Workflow tatsächlich erhält.

```bash
.venv/bin/python -m pytest -q samuel/slices/pr_gates/tests/test_handler.py samuel/adapters/quality/tests
```

**Praxisfall im vorhandenen Prüfadapter.** Ein Team entfernt ein eingebettetes Zugangsmuster aus einer Datei und ersetzt es durch eine Umgebungsvariable. Der alte Wert erscheint dabei weiterhin in den entfernten Zeilen des Git-Diffs. `DiffSecretGate` übergibt den Diff an den Security-Handler. Dessen Befunde zu hinzugefügten Zeilen entscheiden, ob der Adapter einen blockierenden Fund meldet. So kann eine Bereinigung die Prüfung passieren, während das erneute Einfügen desselben Musters scheitert.

Im Entwicklungscheckout lässt sich die Schnittstelle mit einem harmlosen Diff aufrufen:

```python
from samuel.core.bus import Bus
from samuel.core.types import GateContext
from samuel.slices.security.gate import DiffSecretGate
from samuel.slices.security.handler import SecurityHandler

gate = DiffSecretGate(SecurityHandler(Bus()))
context = GateContext(
    issue_number=1,
    branch="feature/config",
    changed_files=["app.py"],
    diff="--- a/app.py\n+++ b/app.py\n+token = from_env()\n",
)
result = gate.run(context)
assert result.gate == "diff_secret_scan" and result.passed is True
```

Für den produktiven Prüflauf registriert der Bootstrap diesen Adapter in der PR-Prüfkette. Das kleine Beispiel prüft nur den Adapteraufruf. Die vorhandenen Tests übergeben auch den gebundenen Prüfgegenstand und verwenden synthetische Muster. Die Fälle `test_allows_secret_removal` und `test_blocks_added_secret_on_bound_subject` zeigen die beiden erwarteten Ausgänge:

```bash
.venv/bin/python -m pytest -q samuel/slices/security/tests/test_handler.py::TestDiffSecretGate
```

[Prüfwirkung im Workflow](../overview/checks.md) · [Gate- und Datenverträge](../reference/contracts.md) · [Externe Scannerergebnisse zuordnen](integrations.md)

## Eine Sprache für den Codekontext ergänzen

Ein Skeleton beschreibt, wo Symbole in einer Datei stehen. Im Entwicklungscheckout einen Builder mit `ISkeletonBuilder.extract(file)` implementieren. Für die unterstützten Endungen eine Liste von `SkeletonEntry` liefern. Für jeden Eintrag Symbolname, Art, Datei sowie Anfangs- und Endzeile anhand einer kleinen Quelldatei vergleichen. Diese Bereiche bestimmen, welchen Ausschnitt der Worker nachladen kann.

So lässt sich im Checkout die bestehende Registrierung an einer echten Produktdatei prüfen. Die Ausgabe enthält die Zeilenbereiche der erkannten Symbole:

```python
from pathlib import Path
from samuel.adapters.skeleton.registry import SKELETON_BUILDERS

source = Path("samuel/adapters/skeleton/python_ast.py")
for entry in SKELETON_BUILDERS[source.suffix].extract(source):
    print(entry.name, entry.line_start, entry.line_end)
```

Den Builder in SKELETON_BUILDERS (`samuel/adapters/skeleton/registry.py`) den gewünschten Dateiendungen zuordnen. Den Fall einer leeren oder nicht analysierbaren Datei und bei optionalen Parsern den Betrieb ohne Parser prüfen. Ein zusätzlicher Builder erweitert die Strukturerkennung. Für sprachspezifische Patchoperationen gilt ein eigener Port.

```bash
.venv/bin/python -m pytest -q tests/test_skeleton.py tests/test_planning_skeleton_integration.py
```

[Codekontext des Referenz-Workers](../overview/reference-worker.md) · [Ports und Feldreferenzen](../reference/contracts.md)

## Ereignisse an einen Empfänger senden

In der Benachrichtigungskonfiguration (`config/notifications.json`) den gewünschten Adapter aktivieren. Slack und Teams verwenden `webhook_url`, der generische Anschluss `url` und optional `headers`. Der generische Adapter sendet ein JSON-Objekt mit Ereignisname, Payload, Korrelationskennung und Zeitstempel per HTTP POST. Für einen Test einen kontrollierten Empfänger verwenden und die Korrelationskennung mit dem Ereignis vergleichen. Bei einem Übertragungsfehler schreibt der Adapter eine Warnung.

Für einen weiteren Empfängertyp im Produkt `INotificationSink.notify(event)` implementieren und den Typ beim Aufbau der Benachrichtigungsadapter in `bootstrap.py` zuordnen. Zugangsdaten aus Testpayloads und Protokollen heraushalten. Die Tests prüfen die Übergabe ohne produktiven Zielkanal.

```bash
.venv/bin/python -m pytest -q samuel/adapters/notifications/tests/test_notifiers.py
```

[Ereignisse im Produkt](../overview/self-extensions.md) · Daten des Webhook-Adapters (`samuel/adapters/notifications/generic_webhook.py`)

## Changelog und Wiki

Mit `samuel changelog --since REV` die Markdown-Änderungsübersicht ab einer gewählten Revision am Terminal prüfen. Ohne explizite Basis dient der höchste erreichbare kanonische Produkttag als Ausgangspunkt. `--out DATEI` schreibt das Delta, `--post-to-issue NUMMER` veröffentlicht ausdrücklich einen SCM-Kommentar. Ein Changelog dokumentiert Änderungen, aber keinen Gate-Pass. Die Wiki-Projektion übernimmt die dafür gebundenen Quellen. Für einen Beitrag den Quellabschnitt ändern und die Projektion prüfen. Für die Veröffentlichung gelten die bestehende Main-Bindung und der eigene Publisher. [Werkzeuge und Aufrufe](../reference/cli.md) · [Beitrags- und Prüfweg](contributing.md)

## Datenvertrag lokal erproben

Im eingerichteten Produktcheckout die vorhandene Consumer-Fixture zusammen mit der Produktvalidierung ausführen:

```bash
.venv/bin/python -m pytest -q tests/test_documentation_capability.py
.venv/bin/samuel-extension validate-manifest --help
.venv/bin/samuel-documentation prepare --help
.venv/bin/samuel-documentation validate --help
```

Der Test legt temporäre Git- und Austauschverzeichnisse an und prüft positive und negative Bindungsfälle. Ein erfolgreicher Durchlauf bestätigt das getestete Verhalten für diese Fixtures. Für einen eigenen Consumer zeigen `tests/fixtures/external_documentation_consumer/capability.json` und `consumer.py` das Manifest und den dateibasierten Austausch.

[Parameter und Ergebnisse der Produktadapter](../reference/adapter-ports.md) · [OWASP-Zuordnung für ein Audit-Ereignis anpassen](owasp.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#adapter-dokumentationsconsumer-und-benachrichtigungen) |
