#!/usr/bin/env bash
# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Legt zaehlwerk als LXC-Container in Proxmox VE an. In der Shell des Proxmox-Servers ausführen:
#   bash -c "$(curl -fsSL https://raw.githubusercontent.com/riedwetter/zaehlwerk/main/lxc/installieren.sh)"
#
# Ohne Rückfragen geht es mit Variablen davor, zum Beispiel: CTID=120 BRIDGE=vmbr1 bash -c "…"
#   CTID, HOSTNAME_CT, VORLAGEN (Speicher für Vorlagen), SPEICHER (Speicher für Container),
#   BRIDGE, VLAN, KERNE, RAM (MB), PLATTE (GB)
SKRIPT="1.0.0 (2027-01-01 17:10)"

main() {
  set -euo pipefail
  local projekt=riedwetter/zaehlwerk
  TEIL=""  # global, weil beim Beenden aufgeräumt wird
  trap 'echo; echo "Abgebrochen in Zeile $LINENO. Nichts Vorhandenes wurde verändert." >&2' ERR
  trap '[ -z "$TEIL" ] || rm -f -- "$TEIL"' EXIT
  ende() { trap - ERR; echo "Fehler: $*" >&2; exit 1; }

  echo "zaehlwerk installieren, Skript $SKRIPT"
  echo

  # --- Voraussetzungen ---
  command -v pct >/dev/null && command -v pvesm >/dev/null || ende "Das ist kein Proxmox-Server. Bitte in der Shell des Proxmox-Servers ausführen, nicht in einem Container."
  [ "$(id -u)" = 0 ] || ende "Bitte als root ausführen."
  [ "$(dpkg --print-architecture)" = amd64 ] || ende "Die Vorlage gibt es nur für 64-Bit-PCs (amd64)."
  local paket; paket=$(dpkg-query -W -f '${Version}' pve-container)
  dpkg --compare-versions "$paket" ge 5.3.1 || ende "pve-container $paket ist zu alt für Debian 13, nötig ist 5.3.1. Bitte zuerst Proxmox aktualisieren."

  # --- Fragen: frage <Variable> <Text> <Vorschlag>, Enter übernimmt den Vorschlag ---
  frage() {
    local wert=${!1:-}
    if [ -z "$wert" ]; then
      if [ -t 0 ]; then read -r -p "$2 [$3]: " wert; fi
      wert=${wert:-$3}
    fi
    printf -v "$1" '%s' "$wert"
  }
  # speicher <Inhalt> <bevorzugt>: ein Name je Zeile, der bevorzugte zuerst
  speicher() { pvesm status --content "$1" --enabled 1 | awk -v p="$2" 'NR>1 && $3=="active" {if($1==p)print "0 "$1;else print "1 "$1}' | sort | cut -d' ' -f2; }
  enthalten() { grep -qxF -- "$1" <<<"$2"; }

  local vorlagen container bruecken
  vorlagen=$(speicher vztmpl local); container=$(speicher rootdir local-lvm)
  [ -n "$vorlagen" ] || ende "Kein Speicher für CT-Vorlagen gefunden. In Proxmox unter Datacenter → Storage bei einem Speicher „Container template“ erlauben."
  [ -n "$container" ] || ende "Kein Speicher für Container gefunden. In Proxmox unter Datacenter → Storage bei einem Speicher „Container“ erlauben."
  bruecken=$(ip -o link show type bridge | awk -F': ' '{print $2}' | grep -vE '^(fwbr|docker|br-)' || true)
  [ -n "$bruecken" ] || bruecken=vmbr0

  echo "Enter übernimmt den Vorschlag in Klammern."
  frage CTID "Nummer des Containers" "$(pvesh get /cluster/nextid)"
  [[ $CTID =~ ^[1-9][0-9]{2,8}$ ]] || ende "Die Nummer muss eine Zahl ab 100 sein."
  pvesh get /cluster/nextid --vmid "$CTID" >/dev/null 2>&1 || ende "Die Nummer $CTID ist schon vergeben."
  frage HOSTNAME_CT "Name des Containers" zaehlwerk
  [[ $HOSTNAME_CT =~ ^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?$ ]] || ende "Der Name darf nur Buchstaben, Ziffern und Bindestriche enthalten."
  if [ "$(wc -l <<<"$vorlagen")" -gt 1 ]; then echo "Speicher für Vorlagen: $(paste -sd' ' <<<"$vorlagen")"; frage VORLAGEN "Vorlage speichern auf" "$(head -1 <<<"$vorlagen")"; fi
  VORLAGEN=${VORLAGEN:-$vorlagen}
  enthalten "$VORLAGEN" "$vorlagen" || ende "Auf „$VORLAGEN“ lassen sich keine Vorlagen speichern."
  if [ "$(wc -l <<<"$container")" -gt 1 ]; then echo "Speicher für Container: $(paste -sd' ' <<<"$container")"; frage SPEICHER "Container speichern auf" "$(head -1 <<<"$container")"; fi
  SPEICHER=${SPEICHER:-$container}
  enthalten "$SPEICHER" "$container" || ende "Auf „$SPEICHER“ lassen sich keine Container speichern."
  if [ "$(wc -l <<<"$bruecken")" -gt 1 ]; then echo "Netzwerk-Bridges: $(paste -sd' ' <<<"$bruecken")"; fi
  frage BRIDGE "Netzwerk-Bridge" "$(head -1 <<<"$bruecken")"
  [[ $BRIDGE =~ ^[A-Za-z0-9_.-]+$ ]] && [ -e "/sys/class/net/$BRIDGE" ] || ende "Die Bridge „$BRIDGE“ gibt es nicht."
  [[ ${VLAN:-1} =~ ^[0-9]{1,4}$ ]] || ende "VLAN muss eine Zahl sein."
  KERNE=${KERNE:-1}; RAM=${RAM:-512}; PLATTE=${PLATTE:-4}
  [[ $KERNE$RAM$PLATTE =~ ^[0-9]+$ ]] || ende "KERNE, RAM und PLATTE müssen Zahlen sein."
  echo

  # --- Neueste Version mit LXC-Vorlage suchen ---
  local antwort version name url summe
  antwort=$(curl -fsSL --retry 2 -m 30 "https://api.github.com/repos/$projekt/releases?per_page=20") || ende "GitHub ist nicht erreichbar oder das Projekt ist nicht öffentlich."
  read -r version name url summe < <(perl -MJSON -e '
    for my $r (@{decode_json(join "", <STDIN>)}) { next if $r->{draft};
      for my $a (@{$r->{assets}}) { next if $a->{name} !~ /^zaehlwerk-debian-[\w.-]+_amd64\.tar\.zst$/;
        print join(" ", $r->{tag_name}, $a->{name}, $a->{browser_download_url}, ($a->{digest} // "") =~ s/^sha256://r), "\n"; exit } }' <<<"$antwort") \
    || ende "Auf GitHub gibt es noch keine Version mit LXC-Vorlage."
  [[ $summe =~ ^[0-9a-f]{64}$ ]] || ende "Zur Vorlage fehlt die Prüfsumme."

  # --- Vorlage laden und prüfen ---
  local datei; datei=$(pvesm path "$VORLAGEN:vztmpl/$name")
  passt() { [ -f "$1" ] && echo "$summe  $1" | sha256sum -c --status; }
  if passt "$datei"; then
    echo "Vorlage $version ist schon vorhanden."
  else
    [ ! -e "$datei" ] || ende "$datei gibt es schon, der Inhalt ist aber ein anderer. Bitte in Proxmox unter CT Templates löschen und neu starten."
    echo "Lade Vorlage $version …"
    mkdir -p "$(dirname "$datei")"
    TEIL="$datei.$$.teil"
    curl -fL --retry 2 --progress-bar -o "$TEIL" "$url" || ende "Die Vorlage konnte nicht geladen werden."
    passt "$TEIL" || ende "Die Vorlage ist unvollständig oder verändert. Bitte noch einmal versuchen."
    mv -n -- "$TEIL" "$datei"; TEIL=""
  fi

  # --- Container anlegen ---
  local optionen=("$CTID" "$VORLAGEN:vztmpl/$name" --hostname "$HOSTNAME_CT" --ostype debian --arch amd64
    --unprivileged 1 --features nesting=1 --cores "$KERNE" --memory "$RAM" --swap 512 --rootfs "$SPEICHER:$PLATTE"
    --net0 "name=eth0,bridge=$BRIDGE,ip=dhcp${VLAN:+,tag=$VLAN}" --onboot 1)
  echo "Lege Container $CTID an …"
  if [ -t 0 ]; then
    echo "Vergib ein root-Passwort für die Konsole des Containers (mindestens 5 Zeichen, die Eingabe bleibt unsichtbar)."
    pct create "${optionen[@]}" --password || ende "Proxmox konnte den Container nicht anlegen, siehe Meldung darüber."
  else
    pct create "${optionen[@]}" || ende "Proxmox konnte den Container nicht anlegen, siehe Meldung darüber."
  fi
  pct start "$CTID" || ende "Container $CTID ist angelegt, startet aber nicht. Die Meldung steht darüber und im Task-Log."

  # --- Auf Adresse und Seite warten ---
  echo "Warte auf eine Adresse vom Router …"
  local ip="" i
  for i in $(seq 30); do
    ip=$(pct exec "$CTID" -- ip -4 -o addr show scope global 2>/dev/null | awk '{sub("/.*","",$4);print $4;exit}' || true)
    [ -z "$ip" ] || break
    sleep 2
  done
  echo
  if [ -z "$ip" ]; then
    echo "Container $CTID läuft, hat aber noch keine Adresse. Prüfe Bridge und VLAN und sieh nach mit:"
    echo "  pct exec $CTID -- zaehlwerk-netz"
    return 0
  fi
  for i in $(seq 15); do curl -fsS --noproxy "$ip" -m 2 -o /dev/null "http://$ip/" 2>/dev/null && break; sleep 1; done
  echo "Fertig. zaehlwerk ${version#v} läuft in Container $CTID."
  echo
  echo "  Adresse:   http://$ip"
  echo "  Anmeldung: admin / admin, danach legst du ein eigenes Passwort fest."
  echo
  echo "Gib dem Container im Router eine feste Zuordnung, damit die Adresse gleich bleibt."
}

main "$@"
