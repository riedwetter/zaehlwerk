#!/bin/bash
# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
# Baut die LXC-Vorlage nach dist/. Braucht Docker und zstd. Weitere Angaben gehen an "docker build".
set -eo pipefail
cd "$(dirname "$0")/.."
VERSION=$(python3 -c 'import json;print(json.load(open("app/aenderungen.json"))[0]["version"])')
ZIEL=dist/zaehlwerk-debian-13_${VERSION}_amd64.tar.zst
mkdir -p dist
docker build --pull -f lxc/Dockerfile -t zaehlwerk-vorlage "$@" .
# Der Inhalt wird in einem Container gepackt, auf dem Rechner wird nichts entpackt.
docker run --rm -i --network none -v /build --entrypoint sh zaehlwerk-vorlage -s <<'S' | zstd -q -15 -T0 -f -o "$ZIEL"
set -e
cp -ax / /build/r 2>/dev/null || cp -ax /bin /boot /etc /home /lib* /media /mnt /opt /root /sbin /srv /usr /var /build/r/
cd /build/r; rm -rf .dockerenv build dev proc sys run tmp; mkdir -p dev proc sys run tmp; chmod 1777 tmp; chmod 555 proc sys
rm -f etc/resolv.conf etc/hostname etc/hosts
echo zaehlwerk > etc/hostname
printf '127.0.0.1 localhost\n::1 localhost ip6-localhost ip6-loopback\n' > etc/hosts
: > etc/resolv.conf
printf '# DHCP ist fest eingestellt. Proxmox aendert diese Datei nicht, solange es\n# /etc/network/.pve-ignore.interfaces gibt. Ohne diese Datei gelten wieder\n# die Netzwerkeinstellungen aus Proxmox.\nauto lo\niface lo inet loopback\n\nauto eth0\niface eth0 inet dhcp\n' > etc/network/interfaces
: > etc/network/.pve-ignore.interfaces
tar --numeric-owner --xattrs --xattrs-include='*' --acls -cf - .
S
echo "$ZIEL"
