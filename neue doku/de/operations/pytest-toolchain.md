# Pytest für ein OCI-Projekt vorbereiten

<!-- Pfadanzeige -->
[Startseite](../index.md) → [Einrichten und betreiben](index.md) → **Pytest für ein OCI-Projekt vorbereiten**
<!-- /Pfadanzeige -->

Ein Projekt mit Pytest benötigt einen ausführbaren Test-Runner für die im Plan vereinbarten Tests. Diese Anleitung gilt für ein intern übergebenes, geprüftes OCI-Kit mit Toolchain-Unterstützung. Für den ersten Auftrag mit einem passenden Python-Unittest genügt der dort beschriebene Unittest-Weg.

## Voraussetzungen

Ein im Plan benannter Test muss dort ausführbar sein, wo S.A.M.U.E.L. den geänderten Code prüft. Dass derselbe Test auf dem Notebook eines Entwicklers läuft, reicht für diese Prüfung noch nicht aus. Erst feststellen, ob das Projekt tatsächlich Pytest und zusätzliche Pakete benötigt. Dann den zu dieser Installation passenden Bestand vorbereiten.

Die Installation und Projektregistrierung müssen für das Zielprojekt vorbereitet sein. Am Dockerhost in Bash in das Verzeichnis des geprüften und entpackten Kits wechseln. Manifest, Archiv und Compose-Dateien müssen aus demselben Release stammen. Die mitgelieferte Lockdatei legt die Versionen von Pytest und seinen Abhängigkeiten fest. Brauchen die Projekttests zusätzliche Python-Pakete, werden auch dafür eine vollständig geprüfte Lockdatei und die passenden Installationspakete (*Wheels*) für das verwendete Linux/amd64-Image benötigt. Die Vorbereitung unterbricht einen laufenden Dienst.

## Toolchain einrichten

Den zuvor unabhängig bestätigten Manifest-Hash und den Archivnamen aus dem zugehörigen Manifest bereithalten. Der Block prüft diese Eingaben und verwendet das vom Installer gebundene Image. Bei abweichendem Präfix oder Compose-Namen die Werte der eigenen Installation einsetzen.

```bash
(
set -e
read -r -p 'Bereits bestätigter Manifest-SHA-256: ' manifest_sha256
[[ "$manifest_sha256" =~ ^[[:xdigit:]]{64}$ ]]
printf '%s  %s\n' "$manifest_sha256" release-manifest.json | sha256sum --check -
read -r -p 'Archivname aus dem geprüften Manifest: ' installer_archive
[[ -n "$installer_archive" && "$installer_archive" != */* && -f "$installer_archive" ]]
toolchain_lock="$PWD/samuel-oci/containers/verifier-pytest.lock"
mkdir -p "$PWD/verifier-wheelhouse"
image_ref=$(sudo sed -n 's/^SAMUEL_IMAGE=//p' /etc/samuel/compose.env)
# compose.env wurde beim offiziellen Install gegen das ausgewählte Manifest gebunden.
sudo docker run --rm --read-only --tmpfs /tmp:rw,nosuid,nodev \
  --user "$(id -u):$(id -g)" --entrypoint python \
  --mount "type=bind,src=$toolchain_lock,dst=/requirements.lock,readonly" \
  --mount "type=bind,src=$PWD/verifier-wheelhouse,dst=/wheelhouse" \
  "$image_ref" -m pip --isolated --disable-pip-version-check download \
  --require-hashes --only-binary=:all: \
  --dest /wheelhouse -r /requirements.lock
toolchain_lock_sha256=$(sha256sum "$toolchain_lock" | cut -d' ' -f1)

# Bestehenden Setup-/Productiondienst stoppen; .env mit normalem Bot bleibt erhalten.
sudo docker compose --env-file /etc/samuel/compose.env \
  -f /etc/samuel/compose/docker-compose.yml stop samuel
sudo bash samuel-oci/tools/samuel-container toolchain \
  --manifest "$PWD/release-manifest.json" --manifest-sha256 "$manifest_sha256" \
  --installer-archive "$PWD/$installer_archive" --compose-dir "$PWD" \
  --requirements-lock "$toolchain_lock" --lock-sha256 "$toolchain_lock_sha256" \
  --wheelhouse "$PWD/verifier-wheelhouse"

# eval.json vor Start prüfen: bestehendes test_cmd wird erhalten.
# Für Node-IDs z.B. "test_cmd": "python -m pytest -q {test}".
sudo bash samuel-oci/tools/samuel-container start \
  --manifest "$PWD/release-manifest.json" --manifest-sha256 "$manifest_sha256" \
  --installer-archive "$PWD/$installer_archive" --compose-dir "$PWD"
)
```

## Bereitschaft kontrollieren

Im Produktionscontainer `samuel doctor` ausführen und Runner, Selektor und Toolchain-Bindung prüfen. Der Installer legt den gebundenen Paketbestand unter `/srv/samuel/toolchains/` an. Eine fehlende oder abweichende Bindung muss vor dem Testlauf geklärt werden. Die Bereitschaftsprüfung führt den im Auftrag vereinbarten Test noch nicht aus.

Mit bereitstehendem Projekt und erfolgreicher Prüfung kann der [erste Auftrag](../getting-started/first-run.md) beginnen.

<!-- Automatisch aus zensical.toml: Seitennavigation -->

|  |  |
| :--- | ---: |
| [Zur Bereichsübersicht](index.md) | [Nach oben](#pytest-für-ein-oci-projekt-vorbereiten) |
