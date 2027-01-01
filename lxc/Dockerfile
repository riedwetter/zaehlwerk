# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
FROM debian:stable
ENV DEBIAN_FRONTEND=noninteractive
# Nur nötig, wenn Debian-Pakete über einen Proxy mit eigenem Zertifikat geladen werden
ARG APT_PROXY=
RUN --mount=type=secret,id=ca,target=/run/ca.crt,mode=0444,required=false rm -f /etc/dpkg/dpkg.cfg.d/docker* /etc/apt/apt.conf.d/docker* /usr/sbin/policy-rc.d \
 && : > /etc/apt/apt.conf.d/99bau \
 && if [ -n "$APT_PROXY" ]; then sed -i 's,http://,https://,' /etc/apt/sources.list.d/*.sources; printf 'Acquire::https::Proxy "%s";\nAcquire::https::CAInfo "/run/ca.crt";\n' "$APT_PROXY" > /etc/apt/apt.conf.d/99bau; fi \
 && apt-get update && apt-get -y dist-upgrade \
 && apt-get -y install --no-install-recommends systemd systemd-sysv dbus libpam-systemd ifupdown isc-dhcp-client iproute2 iputils-ping netbase ca-certificates \
    locales tzdata cron logrotate nano less procps login passwd util-linux apt-utils unattended-upgrades python3 python3-minimal \
 && echo 'de_DE.UTF-8 UTF-8' >> /etc/locale.gen && locale-gen && update-locale LANG=de_DE.UTF-8 \
 && ln -sf /usr/share/zoneinfo/Europe/Berlin /etc/localtime && echo Europe/Berlin > /etc/timezone \
 && printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades \
 && rm /etc/apt/apt.conf.d/99bau && sed -i '/snapshot/d;s,https://,http://,' /etc/apt/sources.list.d/*.sources \
 && useradd --system --home-dir /var/lib/zaehlwerk --shell /usr/sbin/nologin zaehlwerk
COPY app/ /opt/zaehlwerk/
COPY lxc/zaehlwerk.service /etc/systemd/system/
COPY lxc/netz-dhcp.service /etc/systemd/system/
COPY --chmod=755 lxc/netz-dhcp /usr/local/sbin/netz-dhcp
COPY --chmod=755 lxc/zaehlwerk-netz /usr/local/bin/zaehlwerk-netz
COPY --chmod=755 lxc/zuruecksetzen /usr/local/bin/zaehlwerk-passwort-zuruecksetzen
RUN true \
 && ln -s zaehlwerk-netz /usr/local/bin/nebenkosten-netz && ln -s zaehlwerk-passwort-zuruecksetzen /usr/local/bin/nebenkosten-passwort-zuruecksetzen && systemctl enable zaehlwerk.service netz-dhcp.service && printf '\ntimeout 30;\nretry 10;\n' >> /etc/dhcp/dhclient.conf \
 && printf 'Adresse: http://\\4\nKeine Adresse zu sehen? Anmelden und zaehlwerk-netz eingeben.\n\n' >> /etc/issue && systemctl set-default multi-user.target \
 && systemctl mask systemd-networkd.service systemd-networkd.socket systemd-networkd-wait-online.service ifupdown-wait-online.service systemd-udevd.service systemd-udev-trigger.service sys-kernel-debug.mount sys-kernel-config.mount \
 && passwd -l root \
 && apt-get clean && rm -rf /var/lib/apt/lists/* /var/log/*.log /var/log/apt/* /tmp/* /var/cache/debconf/*-old \
 && : > /etc/machine-id && rm -f /var/lib/dbus/machine-id
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
