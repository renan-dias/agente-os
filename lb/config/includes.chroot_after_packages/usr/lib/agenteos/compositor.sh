#!/bin/sh
# AGENTE/OS — escolhe o compositor. GPU de verdade: picom glx (blur, animações).
# Máquina virtual ou renderização por software (llvmpipe): picom xrender leve, sem blur —
# o backend glx congelava a tela no QEMU durante os testes da 0.2.
# Forçar: AGENTEOS_COMPOSITOR=glx|xrender|nenhum  (ou arquivo ~/.agenteos/compositor com a palavra)
pkill -u "$(id -u)" -x picom 2>/dev/null; sleep 0.3
MODO="${AGENTEOS_COMPOSITOR:-$(cat "$HOME/.agenteos/compositor" 2>/dev/null)}"
if [ -z "$MODO" ]; then
  MODO=glx
  if systemd-detect-virt -q 2>/dev/null; then MODO=xrender; fi
  if command -v glxinfo >/dev/null && glxinfo -B 2>/dev/null | grep -qiE "llvmpipe|softpipe|swrast"; then MODO=xrender; fi
fi
case "$MODO" in
  nenhum) exit 0 ;;
  xrender) exec picom --config /etc/xdg/picom-leve.conf -b ;;
  *) picom --config /etc/xdg/picom.conf -b || exec picom --config /etc/xdg/picom-leve.conf -b ;;
esac
