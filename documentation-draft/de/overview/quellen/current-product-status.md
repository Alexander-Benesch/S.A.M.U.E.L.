# Current Product Status

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [S.A.M.U.E.L. verstehen](../index.md) → [Produktgrundlagen](index.md) → **Current Product Status**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 4bc64580a7da114d2356c1d3468c2a046a328639 -->
<!-- Originaldatei: docs/status/CURRENT_PRODUCT_STATUS.md -->

Fachauszug aus `docs/status/CURRENT_PRODUCT_STATUS.md`.

Wer einen konkreten Nachweis sucht, beginnt mit dem Release und der beschriebenen Testumgebung. Erst danach lohnt sich der Blick auf die einzelnen bestandenen oder blockierten Schritte. Die [Auswertung des Ranglistenauftrags](../../assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf) zeigt, wie sich diese Angaben zu einer Entscheidung verbinden.

<!-- Anfang Originaltext -->

<a id="öffentliches-alpha-release-v200a45"></a>

## Aktuelles Alpha-Release

**v2.0.0a61 · Testinstallation ab Veröffentlichung**

Für die Alpha **v2.0.0a61** ist eine frische Testinstallation vorgesehen. Prüfe vor dem Start, ob der [GitHub-Release v2.0.0a61](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61) den Installer und das signierte Manifest für diese Version enthält. Der vorherige Stand [v2.0.0a60](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a60) bleibt separat verfügbar. Verwende für ältere Versionen die Anleitung am jeweiligen Tag.

Die Planung prüft ausdrücklich geforderte Änderungen. Beispiele verleihen keine Schreibrechte. Lies vor der Freigabe den Hinweis „Bestand prüfen“ und vergleiche die konkrete Wirkung mit dem Auftrag.

Bei der Docker-Erstinstallation wählst du den Dashboard-Zugang und richtest dein Administratorkonto ein. Die Voreinstellung ist lokal. Sobald der Installer den Hintergrundstart bestätigt, darfst du sein Terminal schließen. Ein SSH-Tunnel für den Browser bleibt geöffnet. Unter **Einrichtung** wählst du Repository, optional den Branch und die Anbieterzugänge. Weitere Konten sind optional. Wähle **Prüfen und starten** und prüfe im Dashboard, ob der Betriebsstart abgeschlossen ist. [Release auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a61)

Bei fehlenden Workflow-Labels führt **Diagnose → Workflow-Labels prüfen** zum Repository-Check. Bei einer geänderten Identität der registrierten Docker-Arbeitskopie zeigt **Projektbindung prüfen** die Hostaktion. Nach Korrektur **Projekt erneut prüfen** wählen. Einzelne Aufgabenrouten bearbeitet der Operator unter **Settings → LLM Task Configuration → edit**.

**Nachweis für v2.0.0a60**

**[v2.0.0a60](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a60) · 21. Dezember 2026**

Die Alpha ist für neue Testinstallationen auf Linux/amd64 verfügbar. Die Prüfung umfasste den öffentlichen Download, die Einrichtung, den Betriebsstart, die Sperre bei laufender Arbeit und die erneute Anmeldung nach dem Container-Neustart. Ein vollständiger Lauf bis zum Merge mit diesem öffentlichen Image und die Freigabe für Updates stehen aus.

**Nachweis für v2.0.0a59**

Der erste Betriebsstart von v2.0.0a59 gelang im Test trotz eines vorhandenen Issues mit `status:wip`. Das Dashboard meldete den erfolgreichen Abschluss. Der Wechsel zurück zur Administration blieb bei diesem Issue gesperrt. Alle sechs Test-Issues blieben unverändert. Die Prüfung verwendete ein isoliertes Gitea und einen lokalen Modelltestdienst. Die persönliche Betreiberabnahme, ein produktiver Modellauftrag und die vollständige Golden-D0-Qualifikation nach #658 stehen aus.

## Alpha-Testrelease v2.0.0a39

Historischer Nachweis für die damalige interne Veröffentlichung.

Im begrenzten Betrieb für #1207 kann der Betreiber die lokale Ausführung von TEST und IMPORT abschalten. Gate 11 prüft die für den konkreten Auftrag vereinbarten Nachweise. Eine fachliche Abnahme gilt für den begutachteten Änderungsstand.

Historischer Prüfnachweis für die interne Alpha vom 18. November 2026.

Das veröffentlichte Kit stammt aus Commit `0e0523a55c4bf3d802b29ef736ea009c637d9e08`. Auf dem frischen internen Dockerhost wurden Administratoraufnahme, Dashboardkonfiguration, Projektbindung und ausdrücklicher Production-Start ausgeführt. Backup, Restore, Abgleich des State mit dem Witness, Widerruf der Sitzungen und Neustart wurden auf dieser Installation geprüft.

Am 19. November 2026 erreichte das Ranglisten-Issue nach menschlicher Planfreigabe den Merge. Die Tests prüften die vereinbarte Ausgabe der Webseite und der API. Die manuelle Abnahme und das Review waren an den Kandidaten `cdce086bb17cb41d2ea2ec4e876dcaa41656918d` gebunden. Gitea führte den Pflichtlauf #1631 aus und übernahm PR #3 als `2b10ee98d52c9de03fcd296723e64e1ec6b2b1f5`. Das signierte Ereignis und die Git-Eltern bestätigten die Übernahme. Bei einem separaten Kandidaten mit rotem Pflichtcheck wies Gitea den Mergeversuch des Runtime-Bots zurück.

Das veröffentlichte Manifest hat SHA-256 `b5c1600556e4b4150ac51233bae039e508090fa7b5f23b929157a28239e8226a`. Es bindet die sechs beigefügten Dateien jeweils mit Größe und SHA-256. Der Registry-Manifestdigest lautet `sha256:c57b1344ec4dc3ac74247956cf12a8fa9960da006d6f0f370d8bf210f85c994e`. Für eine Installation gelten die Werte der unabhängig geprüften Übergabe.

## Installation und Versionswechsel

Die Installation verwendete eine TUF-Testroot. Die unabhängige Erstübergabe von Bootstrap und initialer Vertrauenswurzel ist weiterhin offen. Das a39-Manifest enthält keine zugelassene Updatequelle. Die [Installationsanleitung](../../getting-started/install.md) beschreibt die benötigten Artefakte und die [Wartungsanleitung](../../operations/maintenance.md) die Voraussetzungen für einen Versionswechsel.

<!-- Ende Originaltext -->

**Weiter im Handbuch:** [Produktstand, offene Nachweise und Roadmap](../status.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#current-product-status) |
