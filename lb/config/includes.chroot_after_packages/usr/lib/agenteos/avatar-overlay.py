#!/usr/bin/python3
"""AGENTE/OS 0.3 — modo visual: o avatar do agente aparece EM CIMA da janela/app onde ele está agindo
(Mãos e Olho na janela ativa, Navegador no navegador agêntico, o Núcleo no Finder etc.). A janela do avatar é
transparente e deixa os cliques passarem. Os eventos chegam do agenteosd por SSE."""
import json, threading, time, subprocess, urllib.request, sys, math, gi, cairo
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib
sys.path.insert(0, "/usr/lib/agenteos")
import v03 as V

COMP = {i: b for i, _n, b in V.SISTEMA}
ALVO_PADRAO = {"maos": "@ativa", "olho": "@ativa", "navegador": "AgenteOS-NavegadorAgentico"}
COR = {"hardware": (0.9, 0.9, 0.9), "seguranca": (0.2, 0.9, 0.4), "escrita": (0.95, 0.8, 0.3), "web": (0.3, 0.6, 1.0), "nucleo": (1, 0.18, 0.18), "codigo": (0.7, 0.45, 1)}
# acessório 7x5 de cada comportamento (1 = pixel aceso): computadorzinho, escudo, lápis, globo, orbe, </>
ACESS = {"hardware": ["1111111", "1000001", "1000001", "1111111", "0011100"], "seguranca": ["1111111", "1011101", "1011101", "0111110", "0011100"],
         "escrita": ["0000011", "0000110", "0001100", "0111000", "1100000"], "web": ["0111110", "1010101", "1111111", "1010101", "0111110"],
         "nucleo": ["0011100", "0111110", "1111111", "0111110", "0011100"], "codigo": ["0100010", "1000001", "0001000", "1000001", "0100010"]}
CORPO = ["00111100", "01111110", "01011010", "01111110", "00111100", "00011000", "01111110", "11111111", "10111101", "10111101", "00100100", "00100100", "01100110"]

def geometria(alvo):
    try:
        if alvo == "@ativa": out = subprocess.run(["xdotool", "getactivewindow", "getwindowgeometry", "--shell"], capture_output=True, text=True, timeout=2).stdout
        else:
            ids = subprocess.run(["xdotool", "search", "--onlyvisible", "--class", alvo], capture_output=True, text=True, timeout=2).stdout.split()
            if not ids: return None
            out = subprocess.run(["xdotool", "getwindowgeometry", "--shell", ids[-1]], capture_output=True, text=True, timeout=2).stdout
        g = dict(l.split("=", 1) for l in out.split() if "=" in l)
        return int(g["X"]), int(g["Y"]), int(g["WIDTH"]), int(g["HEIGHT"])
    except Exception: return None

class Avatar(Gtk.Window):
    def __init__(self, agente, comp):
        super().__init__(type=Gtk.WindowType.POPUP)
        self.agente, self.comp, self.texto, self.t, self.ate = agente, comp, "", 0, 0
        vis = self.get_screen().get_rgba_visual()
        if vis: self.set_visual(vis)
        self.set_app_paintable(True); self.set_default_size(230, 84); self.set_keep_above(True)
        self.connect("draw", self.desenhar); self.connect("realize", lambda *_: self.input_shape_combine_region(cairo.Region()))
        GLib.timeout_add(110, self.tique)
    def tique(self):
        self.t += 1; self.queue_draw()
        if time.time() > self.ate: self.hide()
        return True
    def desenhar(self, _w, cr):
        cr.set_operator(cairo.OPERATOR_CLEAR); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
        s = 4; quica = int(2 * abs(math.sin(self.t / 3))); c = COR.get(self.comp, (1, 1, 1))
        for y, linha in enumerate(CORPO):
            for x, b in enumerate(linha):
                if b == "1":
                    cr.set_source_rgb(*(c if y >= 6 else (0.95, 0.95, 0.95))); cr.rectangle(6 + x * s, 18 + y * s - quica + 6 - 6, s, s); cr.fill()
        for y, linha in enumerate(ACESS.get(self.comp, ACESS["codigo"])):     # acessório "trabalhando" (pisca)
            for x, b in enumerate(linha):
                if b == "1" and (self.t // 3) % 4: cr.set_source_rgb(*c); cr.rectangle(42 + x * 3, 50 + y * 3, 3, 3); cr.fill()
        cr.set_source_rgba(0.03, 0.03, 0.03, 0.9); cr.rectangle(70, 8, 154, 58); cr.fill()
        cr.set_source_rgb(*c); cr.rectangle(70, 8, 3, 58); cr.fill()
        cr.select_font_face("Space Mono", 0, 1); cr.set_font_size(10); cr.set_source_rgb(*c); cr.move_to(80, 24); cr.show_text(self.agente.upper()[:18])
        cr.select_font_face("Geist"); cr.set_font_size(11); cr.set_source_rgb(0.92, 0.92, 0.92)
        linha, y = "", 40
        for p in self.texto.split():
            if cr.text_extents(linha + " " + p).width > 136:
                cr.move_to(80, y); cr.show_text(linha); linha, y = p, y + 14
                if y > 60: break
            else: linha = (linha + " " + p).strip()
        if y <= 60: cr.move_to(80, y); cr.show_text(linha)
        return False
    def mostrar(self, texto, geo):
        x, y, w, h = geo; self.texto = texto; self.ate = time.time() + 7
        self.move(max(0, x + w - 240), max(0, y + 6)); self.show_all()

class Overlay:
    def __init__(self):
        self.av = {}; threading.Thread(target=self.ouvir, daemon=True).start()
    def ouvir(self):
        while True:
            try:
                with urllib.request.urlopen("http://127.0.0.1:7700/api/eventos/stream", timeout=60) as r:
                    for l in r:
                        if l.startswith(b"data: "): GLib.idle_add(self.evento, json.loads(l[6:]))
            except Exception: time.sleep(3)
    def evento(self, e):
        ag = e.get("agente"); alvo = e.get("alvo") or ALVO_PADRAO.get(ag)
        if not alvo or e.get("tipo") in ("fim", "pronto", "erro") and ag not in self.av: return False
        geo = geometria(alvo)
        if not geo: return False
        comp = COMP.get(ag) or next((a.get("comportamento") for a in V.time_agentes() if a["id"] == ag), "codigo")
        a = self.av.get(ag) or Avatar(V.SISTEMA_NOMES.get(ag, ag) if hasattr(V, "SISTEMA_NOMES") else ag, comp); self.av[ag] = a
        a.mostrar(("✓ " if e.get("tipo") in ("fim", "pronto") else "") + (e.get("texto") or e.get("tipo") or ""), geo)
        return False

if __name__ == "__main__":
    Overlay(); Gtk.main()
