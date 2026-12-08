# Current Product Status

<!-- Pfadanzeige -->
[Startseite](../../index.md) → [S.A.M.U.E.L. verstehen](../index.md) → [Produktgrundlagen](index.md) → **Current Product Status**
<!-- /Pfadanzeige -->

<!-- Quellenfassung: 6a5578be2df880cd0927e62909e5cc0286b2191a -->
<!-- Originaldatei: docs/status/CURRENT_PRODUCT_STATUS.md -->

Fachauszug aus `docs/status/CURRENT_PRODUCT_STATUS.md`.

Wer einen konkreten Nachweis sucht, beginnt mit dem Release und der beschriebenen Testumgebung. Erst danach lohnt sich der Blick auf die einzelnen bestandenen oder blockierten Schritte. Die [Auswertung des Ranglistenauftrags](../../assurance/evidence.md#prüfprotokoll-zum-ranglistenlauf) zeigt, wie sich diese Angaben zu einer Entscheidung verbinden.

<!-- Anfang Originaltext -->

<a id="öffentliches-alpha-release-v200a45"></a>

## Aktuelles Alpha-Release

**v2.0.0a55**

Bei der Docker-Erstinstallation wählst du den Anmeldenamen für dein Dashboard-Konto (Vorgabe `admin`) und vergibst ein Passwort. Der Installer prüft Release und Image automatisch. Im Tab **Einrichtung** legst du als Admin ein separates Operator-Konto an und wählst Repository, optional den Branch und den Modellzugang. Mit **Prüfen und starten** wird das Projekt ausgecheckt und der Betrieb gestartet. [Release auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a55)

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
