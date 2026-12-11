#!/bin/sh
# AGENTE/OS 0.3 — sessão do pendrive (live). O instalador é uma coisa, o sistema é outra:
# aqui só existe o necessário para instalar. A parte agêntica é configurada depois, no sistema instalado.
export XDG_CURRENT_DESKTOP=AGENTEOS-INSTALADOR GTK_THEME=AgenteOS:dark
xsetroot -cursor_name left_ptr
setxkbmap br abnt2 2>/dev/null
xfsettingsd --daemon 2>/dev/null
xfwm4 --compositor=off &
/usr/lib/agenteos/compositor.sh
nm-applet >/dev/null 2>&1 &
python3 /usr/lib/agenteos/fundo-instalador.py &
FUNDO=$!
sleep 1
( sudo -n -E calamares || pkexec calamares ) >/tmp/calamares.log 2>&1 &
wait $FUNDO
