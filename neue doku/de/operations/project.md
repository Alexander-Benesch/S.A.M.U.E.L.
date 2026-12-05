# SCM, Projekt und Testwerkzeuge anbinden

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **SCM, Projekt und Testwerkzeuge anbinden**
<!-- /Pfadanzeige -->

Ein Auftrag beginnt in einem Issue auf Gitea oder GitHub. Seinen Code bearbeitet der Worker in einer Arbeitskopie auf dem Installationsrechner. Beides muss zum selben Projekt gehören. Prüft der Betreiber nur die Anmeldung beim Git-Dienst, weiß er noch nicht, ob das richtige Repository eingestellt ist, ob der Bot einen Pull Request anlegen darf und ob die Tests in der lokalen Kopie laufen.

## Repository und Identität

1. In *Einrichtung* Gitea oder GitHub, Basisadresse, Repository und Botzugang passend setzen. Geheimnisse über den für die Installation geschützten Konfigurationsweg hinterlegen.
2. Den Test des eingerichteten Zugangs mit der vorgesehenen Rolle ausführen.
3. Bei einem Fehler die betroffene Operation prüfen. Issues lesen, Kommentare schreiben, Branch anlegen, PR erstellen und Branchschutz lesen benötigen unterschiedliche Berechtigungen. Für die Diagnose den tatsächlichen Providerbefund in *Settings* bzw. `samuel doctor` heranziehen. [Accounts und kleinste Rechte](../getting-started/quellen/install.md#12-accounts-credentials-und-kleinste-rechte)

## Ein SCM mit interner Zertifizierungsstelle anbinden

Scheitert der HTTPS-Zugriff bereits bei der Zertifikatsprüfung, vom zuständigen Betreiber das CA-Bündel für das Ziel-SCM beziehen. Die PEM-Datei muss für den Dienst unter dem eingestellten Pfad lesbar sein. Bei der Containerinstallation ist der Pfad **im Container** maßgeblich. In `config/agent.json` unter `scm` die folgenden Werte in die bestehende Konfiguration eintragen:

```json
{
  "tls_verify": true,
  "ca_bundle": "/etc/ssl/certs/projekt-ca.pem"
}
```

Der Pfad ist ein Beispiel. `scm.tls_verify` ist ausgeliefert aktiv. Bei `scm.ca_bundle: null` verwendet der SCM-HTTP-Client den regulären Vertrauensbestand. Nach Aktivierung der Konfiguration die SCM-Verbindung mit `samuel doctor` im eingerichteten Betrieb prüfen. Ein anschließendes HTTP 403 verweist auf die Berechtigungen des Kontos. Diese Felder betreffen den HTTP-Client für die SCM-API. Für den Git-Transport gelten dessen eigene Einstellungen.

## Ereignisse und Schutzregeln

1. Mit der vorgesehenen Betreiberidentität und `samuel setup-labels` die Labels im Zielrepository vorbereiten.
2. Im Git-Dienst prüfen, an welche Adresse er Ereignisse zustellt. Den eingerichteten Webhook-Endpunkt, die ausgewählten Ereignisse und das gemeinsame Secret mit der Einrichtung in S.A.M.U.E.L. vergleichen.
3. Eine Testzustellung im SCM auslösen. Zuerst das Ergebnis beim Absender lesen und anschließend im Dashboard prüfen, ob die Meldung angekommen ist. Für eine wirksame Planfreigabe müssen später zusätzlich die handelnde Person und die Planfassung stimmen. [Webhook einrichten](../getting-started/quellen/install.md#7-gitea-github-webhook-empfohlen) · [Freigabehandlung im Issue](../workflows/plan-approval.md)

Den Zielbranch im SCM schützen, den exakten nativen CI-Kontext als Pflichtcheck konfigurieren und Rechte für direkten Push und Merge prüfen. Bei einer gesperrten Leseoperation bleibt der Schutzstatus aus Produktsicht ungeklärt. [Branchschutz einrichten und nachlesen](../getting-started/quellen/install.md#8-verbindlich-nativer-schutz-des-release-branches)

## Checkout, Runner und Projektbindung

Den dedizierten lokalen Checkout mit der deklarierten Ausgangsrevision vergleichen. Die Einrichtung speichert die Projektvorbereitung; die Hostregistrierung prüft Checkout, Pfade und Revision und erzeugt die wirksame Bindung. Bei abweichendem Pfad oder falschem Commit die Ursache beim Checkout klären. Den abschließenden Betriebsstart für das tatsächlich eingerichtete Kit ausführen. [Registrierung im Installationsablauf](../getting-started/setup.md)

Für Tests die zum Projekt passende Testpolicy und den vorgesehenen Runner konfigurieren. Ein erkannter Projektmarker ist noch kein installierter Runner. Beim OCI-Python-Weg die zum Image und Projekt gehörige gebundene Toolchain und den gesonderten Doctor-Prüfweg verwenden. Der zulässige Selektor wird vor der Ausführung geprüft. [OCI-Toolchain](../getting-started/quellen/install.md#oci-pythonpytest-toolchain-und-separater-doctor-prüfer-978) · [Test und Kriteriennachweis](../assurance/acceptance.md)

**Weiter im Betrieb:** [Rollen und Bedienrechte prüfen](dashboard.md), dann [Modelle und Prompts konfigurieren](configuration.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#scm-projekt-und-testwerkzeuge-anbinden) |
