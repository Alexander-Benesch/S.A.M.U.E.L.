# Self-Mode

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Self-Mode**
<!-- /Pfadanzeige -->

Im Self-Mode ist das Produktrepository von S.A.M.U.E.L. selbst das Ziel eines Auftrags. Ein Entwicklungsteam kann damit eine Änderung am Referenz-Worker oder am Governance-Core nach denselben nachvollziehbaren Stationen beurteilen wie eine Änderung an einem betreuten Projekt. Der Name bezeichnet den Gegenstand der Arbeit. Über Plan, Übernahme und Installation entscheiden weiterhin die jeweils zuständigen Personen.

**Einsatz zurückgestellt.** Das Self-Profil ist im Code vorhanden. Der Betreiber hat seine Nutzung bis zur Stabilisierung von S.A.M.U.E.L. zurückgestellt. Das offene interne Issue #1137 behandelt die noch zu klärende Trennung zwischen wiederverwendbaren Erweiterungen und tieferen Produkteingriffen. Ein gesonderter geschützter Erweiterungsmodus oder ein Self-Admin-Modus ist damit noch nicht freigegeben.

## Vom Auftrag zum Änderungskandidaten

Der Ausgangspunkt wäre ein Issue im Repository von S.A.M.U.E.L. selbst. Darin könnte das Team zum Beispiel beschreiben, wie ein Modelladapter mit einer abgebrochenen Antwort umgehen soll. Der Betreiber wählt den vorgesehenen Produktcheckout. Das Self-Profil bearbeitet jeweils einen solchen Auftrag.

**Vor der Codeänderung** prüft ein Mensch den Plan, die erlaubten Dateien und die Kriterien. Erst mit der Freigabe beginnt der Worker. **Nach der Codeänderung** kann der lokale Vorlauf Syntax, Änderungsgröße und Pfade prüfen. Der entstandene Commit durchläuft die Gates seines Prüfprofils. Im Pull Request wird der tatsächliche Unterschied sichtbar. Das ausgelieferte Self-Profil startet dort kein automatisches Produktreview.

## Beispielauftrag für einen Modelladapter

**Beispiel für einen späteren Adapterauftrag (illustrativ).** Ein lokaler Modellserver liefert bei einem Abbruch bereits Text, kennzeichnet die Antwort aber als unvollständig. Würde der Adapter diesen Text als fertigen Plan melden, könnte das Team eine unvollständige Arbeitsgrundlage zur Freigabe erhalten. Am vorhandenen Ollama-Adapter lässt sich das gewünschte Verhalten konkret zeigen: Eine ausdrücklich unvollständige Antwort ergibt einen typisierten Fehler. Für eine vollständige Antwort bleiben Text, Modell und verfügbare Zähler erhalten. Die [Entwicklungsanleitung](../development/model-provider.md#eine-unterbrochene-modellantwort-erkennen) macht beide Fälle ohne Modellserver prüfbar.

Für einen künftigen Adapter mit vergleichbarer Antwortsemantik könnte ein Self-Auftrag genau diese beiden Fälle verlangen. Die [Betriebsseite](../operations/self-betrieb.md#beispielauftrag-für-einen-modelladapter) zeigt, was das Team am Plan, am Code und am PR prüfen würde. Für dieses Beispiel wurde kein Self-Lauf ausgeführt.

## Was ändert sich an der Installation?

Bis zu einer Übernahme bleibt der Vorschlag ein Kandidat. Auch ein übernommener Commit aktualisiert die laufende Installation erst durch einen gesonderten Release- und Versionswechsel.

[Self-Mode am Produktrepository betreiben](../operations/self-betrieb.md) · [Self-Profil und Branchprüfung](../reference/quellen/readme-technical.md#11-self-mode) · [Zur Funktionsübersicht](features.md)

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#self-mode) |
