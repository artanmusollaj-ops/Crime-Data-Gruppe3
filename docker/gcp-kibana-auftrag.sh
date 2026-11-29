#!/usr/bin/env bash
#
# Auf der Probe-VM: wartet auf einen Auftrag der Kibana-Steuerung und laedt
# dann Elasticsearch und Kibana neu (seit 29.11.2026, "Ganzer Start" auf der
# Startseite).
#
#   docker/gcp-kibana-auftrag.sh --einrichten   # als Dienst einrichten (gcp-startup.sh)
#   docker/gcp-kibana-auftrag.sh                # warten, als Dienst
#   docker/gcp-kibana-auftrag.sh --einmal       # einmal nachsehen und ggf. laden
#
# **Der Auftrag** ist das Metadatum kibana-auftrag der VM, gesetzt von
# docker/kibana_steuerung.py, nachdem sie das Release in den Eimer der Probe
# kopiert hat: "<release> <UTC-Zeit>". Steht dort etwas anderes als in
# /var/lib/urbancrime/kibana-auftrag (dem zuletzt erledigten), laedt dieses
# Skript - mit denselben Befehlen wie docker/gcp-starten.sh --nur-kibana
# (kibana_auf_vm_befehl): Abbild :aktuell nachschlagen, Release holen und
# einsetzen, pruefe_stand, wenn noetig load_elasticsearch und build_kibana.
#
# **Den Fortschritt** schreibt es in die Gastattribute urbancrime/auftrag,
# urbancrime/phase (laedt, fertig, fehler), urbancrime/seit und bei einem
# Fehler urbancrime/meldung. Die Steuerung liest sie mit
# compute.instances.getGuestAttributes; Voraussetzung ist das Metadatum
# enable-guest-attributes=TRUE (docker/gcp-aufbauen.sh).
#
# **Erledigt** ist ein Auftrag, wenn das Laden durchlief oder scheiterte. Ein
# Fehler wird nicht von selbst wiederholt - ein neuer Druck auf den Knopf
# setzt einen neuen Auftrag. Bricht das Laden ab, weil die VM gestoppt wird
# (Abendstopp), ist er nicht erledigt, und der naechste Start holt ihn nach.
#
# **Als Dienst** startet ihn nur gcp-startup.sh, nach dem Holen des
# Repositorys - nicht systemd beim Booten, sonst liefe beim Start noch der
# alte Stand dieses Skripts. Deshalb ist die Einheit nicht "enabled".
#
set -Eeuo pipefail

SKRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Unter systemd gibt es kein HOME, und gcp-gemeinsam.sh liest es (GCP_ZUSTAND)
# unter "set -u". Am 29.11.2026 brach der Dienst auf der VM daran ab, bevor er
# irgendetwas tat ("HOME: unbound variable"). Der Dienst laeuft als root.
export HOME="${HOME:-/root}"
# kibana_auf_vm_befehl und GCP_STAPEL_DIR; main von gcp-starten.sh laeuft
# beim Einlesen nicht.
# shellcheck source=docker/gcp-starten.sh
source "${SKRIPT_DIR}/gcp-starten.sh"

readonly METADATEN="http://metadata.google.internal/computeMetadata/v1/instance"
: "${KIBANA_AUFTRAG_ERLEDIGT:=/var/lib/urbancrime/kibana-auftrag}"
: "${KIBANA_AUFTRAG_PROTOKOLL:=/var/log/urbancrime-kibana-auftrag.log}"
: "${KIBANA_AUFTRAG_PAUSE_S:=15}"
readonly EINHEIT="/etc/systemd/system/urbancrime-kibana-auftrag.service"

auftrag_lesen() {
    curl -fs -H 'Metadata-Flavor: Google' "${METADATEN}/attributes/kibana-auftrag" || true
}

gast_setzen() {
    curl -fs -X PUT --data "$2" -H 'Metadata-Flavor: Google' \
        "${METADATEN}/guest-attributes/urbancrime/$1" >/dev/null || true
}

# Der Befehl, der laedt - als eigene Funktion, damit die Tests ihn ersetzen.
laden() {
    bash -c "$(kibana_auf_vm_befehl "${GCP_STAPEL_DIR}")"
}

einmal() {
    local auftrag erledigt=""
    auftrag="$(auftrag_lesen)"
    if [[ -z "${auftrag}" ]]; then
        return 0
    fi
    if [[ -f "${KIBANA_AUFTRAG_ERLEDIGT}" ]]; then
        erledigt="$(cat "${KIBANA_AUFTRAG_ERLEDIGT}")"
    fi
    if [[ "${auftrag}" == "${erledigt}" ]]; then
        return 0
    fi
    melde "Auftrag ${auftrag}: laden"
    gast_setzen auftrag "${auftrag}"
    gast_setzen meldung ""
    gast_setzen seit "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    gast_setzen phase laedt
    mkdir -p "$(dirname "${KIBANA_AUFTRAG_ERLEDIGT}")"
    if laden >> "${KIBANA_AUFTRAG_PROTOKOLL}" 2>&1; then
        gast_setzen phase fertig
        melde "Auftrag ${auftrag}: fertig"
    else
        # Die letzte Zeile des Protokolls ist meist der Grund (die Befehle
        # von --nur-kibana melden ihn so); hoechstens 300 Zeichen.
        gast_setzen meldung "$(tail -n 1 "${KIBANA_AUFTRAG_PROTOKOLL}" | cut -c1-300)"
        gast_setzen phase fehler
        warne "Auftrag ${auftrag}: gescheitert, Protokoll ${KIBANA_AUFTRAG_PROTOKOLL}"
    fi
    printf '%s\n' "${auftrag}" > "${KIBANA_AUFTRAG_ERLEDIGT}"
}

einrichten() {
    cat > "${EINHEIT}" <<EINHEIT
[Unit]
Description=Urban Crime: Auftraege der Kibana-Steuerung (docker/gcp-kibana-auftrag.sh)
After=docker.service network-online.target
Requires=docker.service

[Service]
Environment=HOME=/root
ExecStart=/bin/bash ${SKRIPT_DIR}/gcp-kibana-auftrag.sh
Restart=always
RestartSec=30
EINHEIT
    systemctl daemon-reload
    systemctl restart urbancrime-kibana-auftrag.service
    melde "Dienst urbancrime-kibana-auftrag laeuft"
}

main() {
    # Ein Stopp der VM beendet den Dienst mitten im Laden. Ohne diese Falle
    # liefe danach der Zweig "gescheitert" und schriebe den Auftrag als
    # erledigt - der naechste Start holte ihn nicht nach.
    trap 'exit 143' TERM INT
    case "${1:-}" in
        --einrichten) einrichten ;;
        --einmal) einmal ;;
        "") while true; do einmal; sleep "${KIBANA_AUFTRAG_PAUSE_S}"; done ;;
        *) warne "Unbekannt: $1"; return 64 ;;
    esac
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    main "$@"
fi
