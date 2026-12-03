# Produktstand, offene Nachweise und Roadmap

<!-- Pfadanzeige -->
[Startseite](../index.md) → [S.A.M.U.E.L. verstehen](index.md) → **Produktstand, offene Nachweise und Roadmap**
<!-- /Pfadanzeige -->

Bei der Docker-Erstinstallation wählst du den Anmeldenamen für dein Dashboard-Konto (Vorgabe `admin`) und vergibst ein Passwort. Der Installer prüft Release und Image automatisch. Im Tab **Einrichtung** legst du als Admin ein separates Operator-Konto an und wählst Repository, optional den Branch und den Modellzugang. Mit **Prüfen und starten** wird das Projekt ausgecheckt und der Betrieb gestartet. [Release auf GitHub](https://github.com/Alexander-Benesch/S.A.M.U.E.L./releases/tag/v2.0.0a49)

Bei der Bedienprobe mit v2.0.0a49 waren Branchschutzprüfung, Runnerliste in Gitea und das Speichern einer einzelnen Modellroute als Operator erreichbar. Zwei Diagnoseknöpfe führen noch nicht zur passenden Abhilfe. Bei fehlenden Labels unter **Einrichtung → Repository prüfen** die fehlenden Namen anzeigen und ihre Anlage wählen. Bei `project_source_identity_changed` im CLI-Doctor muss der Betreiber auf dem Dockerhost die registrierte Arbeitskopie prüfen. Das Feld **Lokaler Projektordner** ist hierfür schreibgeschützt. Die Bedienabnahme für diese beiden Direktwege ist offen.

## Belegter Betrieb

Für die Einschätzung eines Einsatzes lohnt sich ein Blick auf den jeweiligen Lauf. Was wollte das Team ändern? Kam die Änderung im Zielbranch an? Und für welchen Produktstand ist das belegt? Ein erfolgreicher Auftrag beantwortet diese Fragen für die dabei verwendeten Werkzeuge und Einstellungen. Ob ein anderer Anschluss schon unter denselben Bedingungen erprobt wurde, ist eine eigene Frage.

Der dokumentierte Lauf an der Ranglisten-API umfasst Planfreigabe, Modellaufrufe, Code, Kriterienprüfung, menschliche Bestätigung, Review und Merge. Ein eigener Kontrollfall zeigt die Sperre durch fehlgeschlagene Pflicht-CI. Die illustrative Zahlungsbuchung und die Bibliotheksmigration in der [Einführung](index.md) erklären den Mechanismus. [Realer Produktlauf und Betriebsbedingungen](quellen/current-product-status.md#alpha-testrelease-v200a39)

## Voraussetzungen und offene Grenzen

| Thema | Welcher Stand gilt? |
| --- | --- |
| Installation | Öffentliche Docker-Erstinstallation mit geprüftem Installer und lokalem Administratorkonto. |
| Ausführung | Lokale Tests laufen mit begrenzter Umgebung. Der gesonderte externe Prüfprovider ist implementiert, deaktiviert und noch nicht betrieblich qualifiziert. Eine allgemeine Isolation beliebigen Fremdcodes ist nicht belegt. |
| SCM und Auto-Merge | Funktionsumfang und native Garantien hängen vom Adapter und den Rechten der Installation ab. Für den automatischen Merge ist der nachgewiesene, auf den erwarteten Commit begrenzte SCM-Pfad erforderlich. |
| Self-Mode | Das Profil ist implementiert. Die Nutzung ist bis zur Stabilisierung zurückgestellt. [Einsatz und offene Erweiterungsfragen](self-mode.md) |
| Wirksamkeit | Positive Referenzläufe gelten für die dokumentierten Bindungen. Allgemein übertragbare Messwerte zu Tokenersparnis, Reviewzeit oder Nacharbeit fehlen. |

[Kontrollen und belegte Wirkung](../assurance/quellen/capability-matrix.md) · [Betrieb und Nachweisgrenzen](quellen/product-value-and-evidence.md)

## Roadmap und dokumentierte Entwicklungsrichtung

**An einen konkreten Bedarf geknüpfte Entwicklungsrichtung:** Für die aktive Steuerung fremder Codeproduzenten beschreibt die Architekturentscheidung den möglichen nächsten Schritt nach der passiven Übergabe. Heute kann ein externer Produzent einen fertigen Git-Stand liefern. Ob weitere Adapter oder Protokolle entstehen, hängt laut Integrationsentscheidung von einem konkreten Bedarf ab. Ein Termin oder eine Unterstützung beliebiger Agenten ist daraus nicht ableitbar. [Produktgrenze und Integrationsprofil](../development/quellen/0678-product-boundary-and-integration-profile.md)

Die öffentliche Docker-Erstinstallation ist seit v2.0.0a40 verfügbar. [Installationsanleitung](../getting-started/install.md#öffentliche-alpha-auf-einem-docker-host-installieren)

**Einsatz beurteilen.** Den vorgesehenen Anwendungsfall mit dem belegten Referenzlauf vergleichen. Unterschiede bei Projekt, Modell, Freigaben und Prüfprofil festhalten und entscheiden, welche zusätzliche Erprobung im eigenen Betrieb erforderlich ist.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#produktstand-offene-nachweise-und-roadmap) |
