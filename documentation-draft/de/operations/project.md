# SCM, Projekt und Testwerkzeuge anbinden

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **SCM, Projekt und Testwerkzeuge anbinden**
<!-- /Pfadanzeige -->

Ein Auftrag beginnt in einem Issue auf Gitea oder GitHub. Seinen Code bearbeitet der Worker in einer Arbeitskopie auf dem Installationsrechner. Beides muss zum selben Projekt gehören. Prüft der Betreiber nur die Anmeldung beim Git-Dienst, weiß er noch nicht, ob das richtige Repository eingestellt ist, ob der Bot einen Pull Request anlegen darf und ob die Tests in der lokalen Kopie laufen.

## Welche Prüfungen soll S.A.M.U.E.L. lokal ausführen?

Wähle im Dashboard unter **Einrichtung → Weitere Projekteinstellungen → Prüfweg für das Projekt** zwischen „Ohne lokale Projekttests und Importe“ und „Eingerichtete Projekttests und Importe lokal ausführen“. Bei einer Neuinstallation ist die erste Option ausgewählt. Speichere im Einrichtungsmodus, starte Dienst, Dashboard sowie laufende Watch-/Night-Prozesse neu und prüfe die wirksame Einstellung mit `samuel doctor`. Der Einzelaufruf liest sie beim Start. Beim Update bleiben eine gespeicherte Wahl und der lokale Prüfweg einer bestehenden a52-Prüfpolicy mit Runner-Version, eigenem Testbefehl oder gebundener Toolchain erhalten. Die Werkzeugprobe im lokalen Betrieb belegt die Verfügbarkeit des Runners. Projektpakete, Datenbank, Dienste und Testdaten müssen für das jeweilige Projekt bereitstehen.

Ein passender statischer Nachweis kann beispielsweise eine verlangte Dateiänderung belegen. Für die Lesbarkeit einer Webseite kann eine berechtigte Person die fertige Darstellung am genauen Candidate begutachten. Gate 11 wartet auf diese Bestätigung. Tests werden verbindlich, wenn der Auftrag, die fachliche Anforderung oder die Projektpolicy sie tatsächlich erfordert. Fehlt der erforderliche Prüfweg, benennt die Planung den Grund vor der Freigabe. Ein bestehender Pflichtjob der Kunden-CI bleibt eine gesonderte Mergevoraussetzung. Eine visuelle Abnahme oder ein einzelner erfolgreicher Test belegt keine allgemeine Regressionsfreiheit.

Die fachliche Sichtprüfung bezieht sich auf den Änderungskandidaten vor dem Pull Request. Den grünen Pflichtjob prüft der Branchschutz am PR. Fordert ein Entwurf schon am Kandidaten die Bestätigung dieses CI-Ergebnisses, gibt die Planprüfung ihn zur Korrektur zurück. Die Sichtprüfung und der vorgeschriebene Kundenjob behalten jeweils ihren eigenen Nachweis.

Meldet der Dienst `plan_verification_method_unavailable`, prüfe das genannte Pflichtkriterium und die eingerichtete Prüfmöglichkeit. Bei `plan_verification_policy_changed` gehört der alte Plan zu einem anderen Prüfstand. Verwende den ausdrücklichen Replan mit Begründung und bestätige den neuen Plan nach der Prüfung. Alte Belege verbleiben bei ihrem ursprünglichen Versuch.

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

Verlangt ein Issue die Prüfung einer bestimmten Testklasse, übernimmt der Plan ihren Namen. Einzelne Methoden würden nur einen Teil dieser Zusage abdecken.

Für Tests die zum Projekt passende Testpolicy und den vorgesehenen Runner konfigurieren. Ein erkannter Projektmarker ist noch kein installierter Runner. Beim OCI-Python-Weg die zum Image und Projekt gehörige gebundene Toolchain und den gesonderten Doctor-Prüfweg verwenden. Der zulässige Selektor wird vor der Ausführung geprüft. [OCI-Toolchain](../getting-started/quellen/install.md#oci-pythonpytest-toolchain-und-separater-doctor-prüfer-978) · [Test und Kriteriennachweis](../assurance/acceptance.md)

**Weiter im Betrieb:** [Rollen und Bedienrechte prüfen](dashboard.md), dann [Modelle und Prompts konfigurieren](configuration.md).

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#scm-projekt-und-testwerkzeuge-anbinden) |
