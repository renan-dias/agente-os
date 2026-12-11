#!/bin/sh
# AGENTE/OS 0.2 — parâmetros do `lb config` (live-build 20250505+deb13u1, host Debian 13).
# Uso:  cd lb && sh auto_config.sh && sudo lb build   (ver ../ferramentas/construir.sh para o build em etapas)
lb config noauto \
  --distribution trixie \
  --architectures amd64 \
  --archive-areas "main contrib non-free non-free-firmware" \
  --mirror-bootstrap http://deb.debian.org/debian \
  --mirror-chroot http://deb.debian.org/debian \
  --mirror-binary http://deb.debian.org/debian \
  --mirror-chroot-security http://deb.debian.org/debian-security \
  --mirror-binary-security http://deb.debian.org/debian-security \
  --debian-installer none \
  --bootloaders "grub-pc grub-efi" \
  --binary-images iso-hybrid \
  --apt-recommends false \
  --memtest none \
  --chroot-squashfs-compression-type zstd \
  --image-name agenteos \
  --iso-volume AGENTEOS_02 \
  --iso-application "AGENTE/OS 0.2" \
  --iso-publisher "AGENTE/OS - E. E. Deputado Domingos de Figueiredo" \
  --bootappend-live "boot=live components quiet splash locales=pt_BR.UTF-8 keyboard-layouts=br keyboard-model=abnt2 timezone=America/Sao_Paulo username=instalador user-fullname=Instalador hostname=agenteos" \
  "$@"
