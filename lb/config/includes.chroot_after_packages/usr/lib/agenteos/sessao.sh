#!/bin/sh
# AGENTE/OS 0.3 — tudo o que sobe quando você entra na área de trabalho (sistema instalado).
grep -q "boot=live" /proc/cmdline && exit 0
systemctl --user import-environment DISPLAY XAUTHORITY XDG_CURRENT_DESKTOP DBUS_SESSION_BUS_ADDRESS 2>/dev/null
systemctl --user start agenteosd.service
command -v xdg-user-dirs-update >/dev/null && xdg-user-dirs-update
/usr/lib/agenteos/compositor.sh &
sleep 1
pgrep -u "$USER" -x plank >/dev/null || plank >/dev/null 2>&1 &
python3 /usr/lib/agenteos/chacoalhar.py --detector >/dev/null 2>&1 &
python3 /usr/lib/agenteos/aprendiz.py >/dev/null 2>&1 &
/usr/lib/agenteos/widgets >/dev/null 2>&1 &
python3 /usr/lib/agenteos/widgets-motor.py >/dev/null 2>&1 &
python3 /usr/lib/agenteos/avatar-overlay.py >/dev/null 2>&1 &
if [ ! -f "$HOME/.agenteos/oobe-concluido" ]; then
  sleep 2; agenteos-oobe &
else
  systemctl --user start agenteos-gangorra.service agenteos-escritorio.service 2>/dev/null
  sleep 4; curl -s -H 'X-AgenteOS: 1' -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:7700/api/rotinas/login >/dev/null
fi
wait
