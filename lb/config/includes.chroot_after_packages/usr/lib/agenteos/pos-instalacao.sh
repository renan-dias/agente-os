#!/bin/sh
# AGENTE/OS 0.3 — roda no sistema instalado (Calamares/shellprocess, depois do módulo packages):
# tira do alvo TUDO o que é do instalador e do modo live, e arma o primeiro boot.
rm -f /usr/share/xsessions/agenteos-instalador.desktop /usr/local/share/applications/calamares-install-debian.desktop \
      /etc/lightdm/lightdm.conf.d/90-agenteos-live.conf /usr/share/applications/calamares.desktop /usr/share/applications/install-debian.desktop
systemctl disable agenteos-live.service agenteos-live-vt.service 2>/dev/null || true
rm -f /etc/systemd/system/agenteos-live.service /etc/systemd/system/agenteos-live-vt.service \
      /usr/lib/systemd/system/agenteos-live.service /usr/lib/systemd/system/agenteos-live-vt.service \
      /usr/lib/agenteos/sessao-instalador.sh /usr/lib/agenteos/fundo-instalador.py
for h in /home/*; do [ -d "$h" ] && rm -f "$h/.agenteos/oobe-concluido" "$h/.agenteos/primeiro-boot-concluido" "$h/Desktop/"*calamares* "$h/Área de trabalho/"*calamares*; done
rm -f /etc/xdg/autostart/calamares-desktop-icon.desktop /etc/debian_chroot /etc/xdg/autostart/picom.desktop /etc/xdg/autostart/agenteos-widgets.desktop
# dock: tira o lançador do instalador
for d in /etc/skel/.config/plank /home/*/.config/plank /usr/share/agenteos/plank; do
  [ -d "$d" ] && grep -rl "calamares\|install-debian\|agenteos-instalar" "$d" 2>/dev/null | xargs -r rm -f
done
# pacotes do live/instalador (o módulo packages já tenta; aqui garante, inclusive se o Calamares estiver rodando de fora)
export DEBIAN_FRONTEND=noninteractive
PK=""; for p in calamares calamares-settings-debian live-boot live-boot-initramfs-tools live-config live-config-systemd live-tools user-setup; do
  dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" && PK="$PK $p"; done
[ -n "$PK" ] && apt-get purge -y $PK || true
apt-get autoremove -y --purge 2>/dev/null || true
rm -rf /etc/calamares /lib/live /etc/live /usr/share/calamares 2>/dev/null
# primeiro boot: libera o montador (polkit) até ele terminar
mkdir -p /var/lib/agenteos && touch /var/lib/agenteos/primeiro-boot-pendente
exit 0
