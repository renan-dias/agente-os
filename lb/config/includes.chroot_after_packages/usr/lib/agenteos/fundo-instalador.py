#!/usr/bin/python3
"""Fundo da sessão de instalação: papel de parede da marca + uma barra mínima (Instalar, Rede, Terminal, Desligar)."""
import subprocess, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf
CSS = b"""
window.fundo { background: #050505; }
.barra { background: rgba(14,14,14,0.92); border: 1px solid rgba(255,255,255,0.12); border-radius: 22px; padding: 8px 10px; }
button.b { background: #141414; color: #f2f2f2; border: 1px solid #2c2c2c; border-radius: 999px; padding: 6px 16px; font-family: "Geist"; font-size: 13px; }
button.b:hover { background: #f2f2f2; color: #050505; }
button.pri { background: #f2f2f2; color: #050505; font-weight: 700; }
.rot { font-family: "Geist Mono"; font-size: 11px; color: #8a8a8a; letter-spacing: 2px; }
"""
def run(*c): subprocess.Popen(list(c))
w = Gtk.Window(); w.get_style_context().add_class("fundo"); w.set_type_hint(Gdk.WindowTypeHint.DESKTOP); w.set_decorated(False)
scr = Gdk.Screen.get_default(); W, H = scr.get_width(), scr.get_height(); w.set_default_size(W, H); w.move(0, 0)
prov = Gtk.CssProvider(); prov.load_from_data(CSS); Gtk.StyleContext.add_provider_for_screen(scr, prov, 800)
ov = Gtk.Overlay(); w.add(ov)
try: img = Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale("/usr/share/backgrounds/agenteos/agenteos-instalador.png", W, H, False))
except Exception: img = Gtk.Box()
ov.add(img)
caixa = Gtk.Box(spacing=8); caixa.get_style_context().add_class("barra"); caixa.set_halign(Gtk.Align.CENTER); caixa.set_valign(Gtk.Align.END); caixa.set_margin_bottom(22)
lab = Gtk.Label(label="AGENTE/OS 0.3 · INSTALAÇÃO"); lab.get_style_context().add_class("rot"); lab.set_margin_start(8); lab.set_margin_end(10); caixa.pack_start(lab, False, False, 0)
for rot, cmd, pri in (("Instalar", ["sh", "-c", "pgrep -x calamares || sudo -n -E calamares || pkexec calamares"], True), ("Rede e Wi-Fi", ["nm-connection-editor"], False),
                      ("Terminal", ["xfce4-terminal"], False), ("Reiniciar", ["systemctl", "reboot"], False), ("Desligar", ["systemctl", "poweroff"], False)):
    b = Gtk.Button(label=rot); b.get_style_context().add_class("b")
    if pri: b.get_style_context().add_class("pri")
    b.connect("clicked", lambda _b, c=cmd: run(*c)); caixa.pack_start(b, False, False, 0)
ov.add_overlay(caixa)
w.connect("destroy", Gtk.main_quit); w.show_all(); Gtk.main()
