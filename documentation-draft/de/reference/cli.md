# CLI-Befehle und installierte Programme

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Technische Referenz](index.md) → **CLI-Befehle und installierte Programme**
<!-- /Pfadanzeige -->

[Mein Auftrag steht](../workflows/stopp.md) · [Technische Gründe](gruende.md)

Die lokale CLI arbeitet mit den Rechten des aufrufenden Prozesses und der ausgewählten Installation. In einem Entwicklungscheckout und in einer OCI-Instanz unterscheiden sich Umgebung und Konfigurationspfad. Für Optionen und Subcommands den installierten Stand mit `samuel --help` und `samuel <Befehl> --help` prüfen.

## Hauptbefehle

| Subcommand | Aufgabe | Wichtige Flags |
|------------|---------|----------------|
| `setup` | Gemeinsame Installer-Initialisierung aus bestehenden Env-/`.env`-Werten: SCM-Probe/Required-Check, PROJECT_ROOT, fehlende Schlüssel, private Dateien, Verzeichnisse, Zeitzone und Label-/Doctorprüfung. Keine interaktiven Konfigurationsfragen; normale Konfiguration über Dashboard. Ohne Flag nur Ablösungshinweis und Exit 2 ohne Nebenwirkung. | `--non-interactive` erforderlich; gespeicherte Zeitzone bleibt ohne explizites `TZ` erhalten, ungültige `agent.json` stoppt vor Speicherung. |
| `doctor` | Diagnose mit Fix-Hinweisen: normalisierte Produktversion, getrennte vollständige Build-Revision/Dirty-State, SCM-Konfig + Live-Verbindung, bei Gitea/GitHub Wert und Quelle des Soll-Required-Checks sowie fail-closed exakter Abgleich mit der nativen Release-Branch-Regel, LLM-Provider, Sicherheits-Keys, Verzeichnisse, Default-Configs, PROJECT_ROOT sowie TEST-Runner-/Toolchain-Readiness aus derselben Auflösung wie Planning und Gate 11. Der Dashboard-Schlüsseleintrag prüft nur Präsenz, keine Anmeldung oder Permissions; ein fehlender Legacy-Key bedeutet Startverweigerung, keine ungeschützte API. Ein leerer Sollwert, fehlendes Leserecht oder eine Abweichung ergeben Exit 1; beobachteter SCM-Zustand wird nie zum Sollwert. Das Ergebnis wird ohne Detail-/Secretpayload instanzgebunden für die passive Qualification projiziert. | `--branch-protection-token-file <file>` (nur Branchschutz-GET, geschützte temporäre Datei); `--webhook` (informativer Hook-Metadaten-GET mit Runtimecredential) |
| `install-service` | systemd-Unit mit echten Pfaden/User/installiertem Console-Script generieren (ersetzt die Platzhalter-`samuel.service`). | `--mode watch\|dashboard`, `--write` (nach `/etc/systemd/system/`), `--user`, `--name` |
| `health [--json]` | Aktiver technischer Check (Python, Git-Runtime, Config, State/Authority, SCM, effektive LLM-Taskrouten) mit unverändertem Exitvertrag. Sein Bootstrap startet kein Auto-Resume und übernimmt keine Run-Workspaces. Die Ausgabe trennt `technical_health`, zweckgebundene `operational_readiness` und Doctor-/Audit-`qualification`. Externe LLM-Erreichbarkeit wird nicht live behauptet und ergibt deshalb Readiness `unknown`; State/Config/Authority bleiben kritisch. | – |
| `run <issue>` | Startet den aktiven Workflow mit `IssueReady`. Ein eigener Stopp oder Abbruch ergibt Exit 1, auch bei `ReviewBlocked` nach einem PR. Bei `review_contract_invalid` erfüllt die Modellantwort den Reviewvertrag nicht. Als Operator den Versuch mit `samuel recovery inspect 12` für Issue 12 prüfen und den Reviewstatus am PR kontrollieren. Exit 0 erlaubt offene manuelle Schritte. Der Aufruf autorisiert eine neue Klärungsserie nach Timeout, Rundenerschöpfung oder Source-Supersession. | `--workflow <name>` (Override) |
| `replan <issue>` | Aktiven Plan und seine Freigabe nachvollziehbar widerrufen, danach einen neuen Plan mit neuer Freigaberunde erzeugen | `--reason <text>` (Pflicht), `--workflow <name>` |
| `recovery inspect\|end\|replan\|resume <issue>` | Aktuellen Versuch prüfen, explizit beenden, neu planen oder vorhandene technische Checkpoints fortsetzen | `--version <version>` aus inspect für Mutationen; `--reason <text>` für end/replan |
| `watch` | Polling-Loop, scannt nach Issues mit Workflow-Label | `--once`, `--interval <s>` |
| `dashboard` | HTTP-Server mit Web-Dashboard und REST-API; Operator-Konfiguration ist standardmäßig eingefroren | `--host`, `--port` (Default 7777), `--configuration-mode production\|setup` (Default `production`) |
| `setup-labels` | Workflow-/Risk-/Scope-Labels auf dem SCM anlegen (idempotent, liest `config/labels.json`) | – |
| `refresh-pricing` | vorhandenen Modell-/Benchmark-/Preiscache aktualisieren; keine Liveeignungs- oder Routingfreigabe | – |
| `replay` | Audit lesen und Snapshot/Timeline ausgeben; `--publish` publiziert ausschließlich auf einen frischen No-op-Bus ohne Produkthandler. DLQ-Replay ist davon getrennt | `--issue <n>`, `--run <correlation-id>`, `--publish` |
| `audit` | HMAC-Chain des Audit-Logs auf Manipulationen pruefen | `verify` |
| `dlq` | Fehlgeschlagene Events auflisten oder erneut publizieren | `list`, `replay <id>`, `--limit <n>` |
| `changelog` | Markdown-Delta aus git log erzeugen (`feat`/`fix`/`refactor`/...-Commits mit `(#NNN)`-Ref). Default-Start ist der höchste erreichbare kanonische Produkt-Tag; Phasenmarker zählen nur mit explizitem `--phase`. | `--since <rev>`, `--phase <n>` (mappt auf `phase-n-complete`), `--post-to-issue <n>` (Kommentar in Gitea-Issue), `--out <delta-file>` |
| `maintenance` | Internes, lokal aufgerufenes Wartungsprotokoll für die Installerintegration; hält vorhandene Sperren bis zum festen Abschlusssignal. Führt selbst keine Hostaktion aus. | `--target setup\|production\|stopped`, `--binding SHA256`, `--reason TEXT`; optional `--backup-before-transition` nur für `production` |
| `state` | SQLite-State vor dem normalen Bootstrap diagnostizieren, einen Claim aufgeben oder den unterstützten Restore/Reconcile bedienen; Ausgabe enthält Schema/Mount/Pragmas/Tabellen oder nur Zähler, niemals gespeicherte Payloads. | `status`, `dump`, `abandon-healing`, `restore`, `reconcile-status\|scan\|classify\|complete`, `--json`, für `status`/`dump` auch `--read-only` |
| `identity` | Lokalen Dashboard-Identity-State ohne Provider-/Workflow-Bootstrap diagnostizieren, ersten Administrator initialisieren, den Legacy-Cutover atomar ausführen oder nach Restore lokal recovern. Lokale Mutationen verwenden den vorhandenen signierenden JSONL-Writer; ein Auditfehler meldet keinen erfolgreichen Abschluss. Passwörter kommen aus einer eigentümergebundenen Datei mit Modus 0600 oder strenger; Bootstrap unterstützt alternativ zweimalige verdeckte Terminaleingabe ohne Passwortdatei. | `status`, `bootstrap`, `cutover`, `recover`, `--username`, `--password-file` oder nur für Bootstrap `--prompt-password`, `--reason`, `--client-inventory-confirmed`, `--json` |
| `retention` | Katalog ohne normalen Bootstrap prüfen, Kategorie-Autorität explizit steuern, einen exakt gebundenen allowlist-basierten Plan ausführen, ein SQLite-konsistentes Managed Backup erzeugen oder Scoreableitungen event-/EWMA-frei wiederholen. Ausgeliefert ist keine Kategorie aktiv und es existiert kein Scheduler. | `dry-run`, `approve`, `activate`, `suspend`, `pause`, `unpause`, `execute`, `backup`, `replay-scores`, `--category`, `--plan-digest`, `--cutoff-utc`, `--reason`, `--json` |
| `evidence` | Einen explizit benannten vorhandenen Gitea-Actions-Run begrenzt lesen, gegen ein `EvaluationSubject` bewerten und als unveränderliche Advisory-Observation speichern. Startet keinen Run und besitzt keine Gate-/Dispatch-/Mutationswirkung. | `assess`, `--run-id`, `--attempt`, `--subject`, `--workflow`, `--event`, `--max-age-seconds`, `--issue`, `--json` |
| `candidate` | Einen bestehenden vollständigen Git-Head dem aktiven, menschlich freigegebenen Plan zuordnen. `submit` führt die statischen Vorprüfungen aus. Nach deren Bestehen bewertet es vorhandene, zum Prüfgegenstand und zur Planfreigabe passende Evidence. Fehlt sie, meldet der Befehl einen Wartezustand. `request` kann bei qualifiziert aktiviertem Provider einen gebundenen Prüfauftrag anfordern oder dessen bestehenden Zustand abgleichen. Bei deaktiviertem Provider wird die Anforderung abgelehnt. Nur `--new-request` erzeugt bewusst eine neue Requestidentität. Beide passiven Varianten erstellen keinen PR und besitzen keine Implementierungs-/Healingwirkung. Exit 0 = gebundener passiver Erfolg, 1 = terminal abgelehnt/fehlgeschlagen, 2 = Provider-Evidence ausstehend. | `submit\|request <issue>`, `--head <full-sha>`, `--new-request` nur mit `request`, `--json` |
| `resume` | Gebundene Finalisierungs-Checkpoints mit `list`/`inspect` ohne Bootstrap lesen; gezielt/gesamt fortsetzen oder nach Operatorprüfung aufgeben und bereinigen weiterhin über den normalen Bootstrap. `attempt` und `resume` sind Aliases. | `list`, `inspect <key>`, `attempt\|resume [<key>]`, `abandon <key> --reason <text>`, `cleanup <key> --reason <text>`, `--json` |
| `workspace` | Gemeinsame Worktree-Registry ohne SCM-/LLM-/Workflow-Bootstrap inspizieren, terminale Einträge bereinigen, aktive Einträge begründet quarantänisieren oder bereits geprüfte Quarantäne-Evidence explizit verwerfen. | `list`, `inspect <id>`, `prune`, `quarantine <id> --reason <text>`, `discard <id> --reason <text>`, `--json` |

## Optionen für Einzelauftrag, Wartung und Wiederherstellung

| Befehl | Option und Zweck |
| --- | --- |
| `run` | `--self` wählt den Self-Mode-Kontext. `--allow-non-main` erlaubt im Self-Mode ausdrücklich einen abweichenden Arbeitsbranch. Für Arbeiten am Produkt gelten zusätzlich die [Self-Mode-Regeln](../overview/self-extensions.md). |
| `maintenance` | `--resume-pending` setzt ausschließlich den exakt gebundenen, offenen Production-Wartungsvorgang fort. Ziel, Bindung und Grund gehören zum Aufruf. |
| `state` | Für das Aufgeben eines Healing-Anspruchs die Beobachtung mit `--observation-key` und `--reason` benennen. Beim Wiederherstellen und Abgleichen kennzeichnen `--source`, `--operation-id` und gegebenenfalls `--supersede-operation-id` Quelle und Vorgang. `--object-type`, `--object-key` und `--classification` beziehen die Einstufung auf ein bestimmtes Objekt. Zulässige Werte sind `verified_effect`, `verified_absent` und `abandoned`. [Abgleich nach der Wiederherstellung](../operations/restore.md) |
| `retention` | Für die Rekonstruktion von Scoreableitungen beschränkt `--issue` die Auswahl. `--eval-config-dir` kann für mehrere Verzeichnisse mit `eval.json` wiederholt werden. |

## Weitere Programme

| Programm | Aufrufer, Fähigkeit und Ergebnis | Betriebsgrenze und Quelle |
| --- | --- | --- |
| `samuel-release` | Der Betreiber prüft gebundene Artefakte, bereitet lokale Releaseumgebungen vor, verifiziert und aktiviert einen Zielstand. | Lokaler Releasepfad und unterstützter Vertrauensanker erforderlich. Release-CLI (`samuel/local_release.py`) |
| `samuel-git-askpass` | Git fordert für eine zugelassene Operation am gebundenen Repository Transportzugangsdaten an. | Interner Helfer mit begrenztem Einsatzbereich. Git-Transport (`samuel/adapters/git_transport/askpass.py`) |
| `samuel-extension` | Integratoren prüfen Manifest, Anfrage und Antwort gegen das öffentliche Datenschema. | Schemakonformität allein erteilt weder Ausführungsrecht noch Publikationsfreigabe. Extension-CLI (`samuel/extensions/cli.py`) |
| `samuel-documentation` | Ein externer Consumer kann Inventaranfrage, Git-Blobs und Antwort prüfen und die gebundene statische Projektion bereitstellen. | Begrenzte Claimfamilie, betrieblich getrennt vom Produktworkflow. Dokumentations-CLI (`samuel/documentation_cli.py`) |
| `samuel-container` | Der Betreiber installiert und verwaltet die einzelne OCI-Projektinstanz und führt die unterstützten Wartungs- und Updateaktionen am Host aus. | Separater Installer-/Hostweg mit gebundenen Artefakten und lokalen Rechten. [OCI-Betrieb](../operations/quellen/container-release-operations.md) |

### Eine geprüfte Dokumentationsprojektion schreiben

`samuel-documentation validate` prüft das Ergebnis. `publish` prüft es erneut und schreibt die abgeleiteten Dateien in ein Git-Ziel. Der vollständige Aufruf verwendet folgende Eingaben:

| Argument | Eingabe und Ergebnis |
| --- | --- |
| `--repository-root`, `--exchange-root` | Lokaler Quellcheckout und Verzeichnis der ausgetauschten Dateien. |
| `--request`, `--result` | Pfade zum vorbereiteten Auftrag und zur Antwort des Consumers. |
| `--remote`, optional `--branch` | Eigenes Zielrepository ohne Zugangsdaten in der URL. Vorgabe für den Zielbranch ist `main`. |
| `--source-url-template` | HTTP(S)-Quelllink mit den Platzhaltern `{head_sha}` und `{path}`. |
| **`--receipt`** | Erforderlicher lokaler Ausgabepfad für die JSON-Quittung. Sie nennt unter anderem Quellstand, Zielcommit, Status und veröffentlichte Dateien. |

Bei einem bereits befüllten, unverwalteten Ziel hält der Publisher an. Erst nach Prüfung des gesamten Zielbestands kann der Betreiber ausdrücklich `--adopt-existing-head` mit dem exakten bisherigen Zielcommit angeben. Für den ersten Test eignet sich ein eigenes leeres Ziel. [Vollständiges lokales Beispiel mit Erfolgskontrolle](../development/extensions.md#einen-dokumentationsauftrag-bis-zur-quittung-durchspielen)

### Verzeichnisse und Python für lokale Releases

Die Unterbefehle `samuel-release init`, `stage`, `activate` und `verify` verwenden dieselben Layoutoptionen. Wer eigene Verzeichnisse verwendet, muss sie über alle Schritte hinweg konsistent angeben.

| Option | Vorgabe | Inhalt |
| --- | --- | --- |
| `--install-root` | `/opt/samuel` | Installierte Releasestände und aktiver Stand |
| `--config-root` | `/etc/samuel` | Instanzkonfiguration |
| `--data-root` | `/var/lib/samuel` | Persistente Laufzeitdaten |
| `--log-root` | `/var/log/samuel` | Laufzeitprotokolle |
| `--service-root` | `/srv/samuel` | Dienstbezogene Arbeitsverzeichnisse |

Nur bei `stage` wählt `--python` den Interpreter zum Anlegen der Release-venv. Ohne diese Option verwendet das Werkzeug seinen eigenen laufenden Python-Interpreter. Bei der [OCI-Installation](../getting-started/install.md) übernimmt der Hostinstaller die dafür vorgesehene Verzeichnis- und Artefaktbindung.

### Welche Eingaben reicht der OCI-Installer intern weiter?

Beim manifestgebundenen Aufruf bezeichnet `--image` die gebundene Imagereferenz. Im Bootstrap-Ablauf ermittelt der Installer diese Referenz selbst. Bei der Erstinstallation bindet er mit `--release-source` den geprüften Herkunftsbeleg. Bei einem vorbereiteten Update gehören `--update-preparation` (Datei im Installationscache) und `--update-preparation-sha256` (zu prüfender Digest) zusammen. Diese Übergaben erklären die Diagnoseausgabe des Hostwerkzeugs. Der reguläre [Versionswechsel](../operations/maintenance.md) beginnt mit der dokumentierten Releaseauswahl.

## Welcher Aufruf verändert den Zustand?

Vor einer Bestandsaufnahme zuerst mit `samuel resume list --json` die offenen Zwischenstände und mit `samuel resume inspect CHECKPOINT_KEY --json` die Zuordnung lesen. Ersetze `CHECKPOINT_KEY` durch den konkreten Schlüssel aus der Liste. Beide Befehle lesen ohne Start der Laufzeitumgebung. Auch `samuel state status --read-only --json` liest nur.

Bei `samuel replay`, `samuel audit verify` und `samuel dlq list` kann der Programmstart bei aktivierter automatischer Fortsetzung offene Vorgänge anstoßen. Das gilt auch dann, wenn die Wiedergabe selbst einen leeren Bus verwendet. `audit verify` kann außerdem den Qualifikationsstand festhalten und bei einem Fehler ein Ereignis auslösen.

**Eine Fortsetzung verändert den Zustand.** Mit `samuel resume attempt CHECKPOINT_KEY --json` kann der Betreiber die gebundene Operation auslösen. Ohne Schlüssel erfasst der Befehl alle fortsetzbaren Zwischenstände. Bei mehreren offenen Arbeitsbereichen vorab die Zuordnung aller prüfen und den Betrieb klären. Selbst mit Schlüssel kann die Prüfung andere aktive Arbeitsbereiche ohne Prozesssperre in Quarantäne versetzen. Bei `waiting_human_acceptance` bleibt die menschliche Abnahme auch mit Exitcode 0 offen. Ergebnis und externe Wirkung getrennt kontrollieren.

Die technische Referenz beschreibt Befehle und ihre Wirkung. Prüfe verfügbare Optionen am installierten Stand mit `samuel <Befehl> --help`. Zum Beispiel zeigt `samuel identity --help` die Option `--resume-bootstrap`. Der Installer kann damit bei der interaktiven Wiederaufnahme der ersten Administratoreinrichtung das bereits angelegte Konto erhalten. Die Option setzt `identity bootstrap` und `--prompt-password` voraus. Vor Restore, Replan oder Wiederzustellung den jeweiligen [Betreiberablauf](../operations/index.md) lesen. [Technische CLI-Referenz](quellen/readme-technical.md#16-cli-reference)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#cli-befehle-und-installierte-programme) |
