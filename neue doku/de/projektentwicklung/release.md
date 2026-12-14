# Interner Releaseprozess und Abnahme

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Wie S.A.M.U.E.L. entwickelt wird](index.md) → **Interner Releaseprozess und Abnahme**
<!-- /Pfadanzeige -->

Ein übernommener Pull Request liefert einen neuen Produktstand. Für ein Release muss nachprüfbar sein, welche Artefakte aus genau diesem Stand gebaut wurden und welche davon beim Empfänger angekommen sind.

## Vom integrierten Commit zum Tag

1. **Kandidaten festlegen.** Den vollständigen Commit auf dem maßgeblichen `main`, Zielversion und datierten Changelog prüfen. Die Releaseprüfung erwartet einen sauberen Checkout. Bei einem ausdrücklich als Golden-D0-Kandidat vorgesehenen Release muss zuvor die vollständige [Golden-Probe](golden-tests.md) für genau diesen Kandidaten vorliegen.
2. **Artefakte vor dem Tag prüfen.** `tools/release_gate.py` prüft im Modus `pre-tag` die geplante Version, Wheel, Quelldistribution und Runtime-Lock. Das Manifest bindet Version, Tag, Commit, Dateigrößen und Prüfsummen. Beim OCI-Weg zusätzlich Installer-Kit, Compose-Dateien und das geprüfte Image zuordnen.
3. **Freigabe und Tag trennen.** Erst nach den erforderlichen Vorprüfungen den annotierten Tag einmalig anlegen. Nach dem Tag muss die Version aus dem Tag selbst bestimmbar sein. Die Tag-CI prüft sie erneut im Modus `post-tag`. Ein fehlerhafter Kandidat erhält eine reguläre Korrektur.

## Veröffentlichung nachweisen

Für den Empfänger ist entscheidend, ob sich das bereitgestellte Paket auf den geprüften Commit zurückführen lässt. Ein Tag bezeichnet den Stand im Repository. Für die Übergabe werden zusätzlich die tatsächlich ausgelieferten Dateien und ihre Prüfwerte gebraucht. Erst mit diesen Angaben kann der Betreiber die Lieferung vor der Installation vergleichen.

Die berechtigte Publisherrolle veröffentlicht die gebundenen Artefakte. Anschließend Tagziel, heruntergeladene Assets, Prüfsummen und gegebenenfalls Registry-Digest unabhängig zurücklesen. Bei einer Unterbrechung zuerst den tatsächlich vorhandenen Zustand ermitteln. Ein bereits veröffentlichtes Release wird nicht überschrieben.

Die Releasebeschreibung nennt Version, Commit, Lieferumfang, wirksame Änderungen, bekannte Einschränkungen und die konkrete Installations- oder Updategrenze. Für die Installation wird der veröffentlichte Stand frisch bezogen. Technischer Start, erfolgreicher Arbeitsablauf und formale Abnahme erhalten jeweils ihren eigenen Befund.

Der Release-Abgleich umfasst beide Standardzweige. Nach der Veröffentlichung auf Gitea und GitHub jeweils `main` frisch abrufen. Den Produktcode mit dem freigegebenen Tag vergleichen und die README, das Installationskapitel und den Handbuchentwurf vom Standardzweig aus öffnen. Installer-Link und angezeigte Version müssen zum neuen Pre-Release führen. Das Modulverzeichnis am Produktcode prüfen und die Lesefassung mit ihren Verweisen bauen. Beide Wikis aus dem zugehörigen Hauptzweig veröffentlichen und die gerenderten Installationsseiten erneut öffnen. Den öffentlichen Produkthinweis und den internen Handbuch-Download auf dieselbe Version setzen.

Die ausführbaren Releasevorgaben stehen in `docs/VERSIONING.md` unter „Ausführbarer Release-Prozess“, der OCI-Liefervertrag in `docs/CONTAINER_RELEASE_OPERATIONS.md`. Der [Installationsweg für Betreiber](../getting-started/install.md) beginnt mit der Übergabe des geprüften Kits.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#interner-releaseprozess-und-abnahme) |
