#!/usr/bin/python3
"""AGENTE/OS 0.3 — motor de widgets. Desenha na área de trabalho os widgets que a IA gerou (~/.agenteos/widgets/*.json).
Cada widget é uma SPEC JSON validada (nunca código): tipo + fonte de dados de uma lista fechada. O motor só sabe desenhar
medidor, número, gráfico, lista, texto e atalhos — por isso um modelo pequeno não consegue quebrar nem invadir nada."""
import os, sys, json, glob, math, subprocess, urllib.request, urllib.parse, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib
sys.path.insert(0, "/usr/lib/agenteos")
import v03 as V

DIRW = os.path.expanduser("~/.agenteos/widgets")
COR = {"branco": (0.92, 0.92, 0.92), "vermelho": (1, 0.18, 0.18), "cinza": (0.6, 0.6, 0.6)}
TAM = {"medidor": (220, 150), "numero": (220, 110), "grafico": (260, 140), "lista": (260, 190), "texto": (260, 110), "atalhos": (260, 96)}

def dados(fonte):
    try:
        with urllib.request.urlopen("http://127.0.0.1:7700/api/v3/widgets/dados?fonte=" + urllib.parse.quote(fonte), timeout=3) as r: return json.loads(r.read())
    except Exception: return {}

class Widget(Gtk.Window):
    def __init__(self, spec):
        super().__init__(title="agenteos-widget " + spec["titulo"])
        self.spec = spec; self.d = {}; w, h = TAM.get(spec["tipo"], (240, 120))
        self.set_decorated(False); self.set_skip_taskbar_hint(True); self.set_skip_pager_hint(True); self.set_keep_below(True)
        self.set_type_hint(Gdk.WindowTypeHint.DESKTOP if False else Gdk.WindowTypeHint.UTILITY); self.stick(); self.set_accept_focus(False)
        tela = self.get_screen(); vis = tela.get_rgba_visual()
        if vis: self.set_visual(vis)
        self.set_app_paintable(True); self.set_default_size(w, h); self.tam = (w, h)
        if spec["tipo"] == "atalhos":
            caixa = Gtk.Box(spacing=6, margin=10, valign=Gtk.Align.END); caixa.set_margin_top(34)
            for a in spec.get("atalhos", []):
                b = Gtk.Button(label=a["rotulo"]); b.connect("clicked", lambda _b, app=a["app"]: self.abrir(app)); caixa.pack_start(b, True, True, 0)
            self.add(caixa)
        area = Gtk.DrawingArea() if spec["tipo"] != "atalhos" else None
        if area: area.connect("draw", self.desenhar); self.add(area); self.area = area
        else: self.connect("draw", self.fundo_atalhos)
        self.connect("button-press-event", self.arrastar); self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.atualizar(); GLib.timeout_add_seconds(max(2, int(spec.get("atualizar_s", 10))), self.atualizar)

    def abrir(self, app):
        if app in V.APPS_OK:
            subprocess.Popen(["setsid", "-f", app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def arrastar(self, _w, e):
        if e.button == 1: self.begin_move_drag(e.button, int(e.x_root), int(e.y_root), e.time)

    def atualizar(self):
        if self.spec["tipo"] != "atalhos": self.d = dados(self.spec["fonte"]); self.area.queue_draw()
        return True

    def caixa(self, cr, w, h):
        cr.set_source_rgba(0.04, 0.04, 0.04, 0.82); r = 10
        cr.new_sub_path(); cr.arc(w - r, r, r, -math.pi / 2, 0); cr.arc(w - r, h - r, r, 0, math.pi / 2); cr.arc(r, h - r, r, math.pi / 2, math.pi); cr.arc(r, r, r, math.pi, 3 * math.pi / 2); cr.close_path(); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.08); cr.set_line_width(1); cr.rectangle(0.5, 0.5, w - 1, h - 1); cr.stroke()
        cr.select_font_face("Space Mono"); cr.set_font_size(10); cr.set_source_rgb(0.55, 0.55, 0.55); cr.move_to(14, 22)
        cr.show_text(self.spec["titulo"].upper()[:30] + "  · IA")

    def fundo_atalhos(self, w, cr):
        cr.set_operator(0); cr.paint(); cr.set_operator(2); a = w.get_allocation(); self.caixa(cr, a.width, a.height); return False

    def desenhar(self, area, cr):
        a = area.get_allocation(); w, h = a.width, a.height
        cr.set_operator(0); cr.paint(); cr.set_operator(2)
        self.caixa(cr, w, h); d = self.d; t = self.spec["tipo"]; cor = COR.get(self.spec.get("cor"), COR["branco"])
        if t in ("medidor", "numero"):
            v = d.get("valor", 0) or 0
            if t == "medidor":
                cx, cy, r = w / 2, h - 34, 54
                cr.set_line_width(10); cr.set_source_rgba(1, 1, 1, 0.1); cr.arc(cx, cy, r, math.pi, 2 * math.pi); cr.stroke()
                cr.set_source_rgb(*cor); cr.arc(cx, cy, r, math.pi, math.pi + math.pi * min(100, v) / 100); cr.stroke()
                cr.select_font_face("Doto", 0, 1); cr.set_font_size(30); txt = f"{v:.0f}"; ext = cr.text_extents(txt); cr.move_to(cx - ext.width / 2, cy - 4); cr.show_text(txt)
                cr.select_font_face("Space Mono"); cr.set_font_size(10); cr.set_source_rgb(0.6, 0.6, 0.6); cr.move_to(cx - 30, cy + 18); cr.show_text((d.get("unid") or "")[:10])
            else:
                cr.select_font_face("Doto", 0, 1); cr.set_font_size(40); cr.set_source_rgb(*cor); cr.move_to(14, 70); cr.show_text(f"{v:.0f}".replace(".", ","))
                cr.select_font_face("Space Mono"); cr.set_font_size(11); cr.set_source_rgb(0.6, 0.6, 0.6); cr.move_to(14, 92); cr.show_text(f"{d.get('unid', '')} {d.get('texto', '')}"[:34])
        elif t == "grafico":
            s = d.get("serie") or []
            if len(s) > 1:
                x0, y0, gw, gh = 14, 34, w - 28, h - 50
                cr.set_source_rgb(*cor); cr.set_line_width(1.6)
                for i, v in enumerate(s):
                    x = x0 + gw * i / (len(s) - 1); y = y0 + gh * (1 - min(100, v) / 100)
                    cr.line_to(x, y) if i else cr.move_to(x, y)
                cr.stroke()
                cr.select_font_face("Space Mono"); cr.set_font_size(11); cr.move_to(w - 64, 22); cr.show_text(f"{s[-1]:.0f}{d.get('unid', '')}")
        elif t == "lista":
            cr.select_font_face("Space Mono"); cr.set_font_size(11.5); cr.set_source_rgb(*cor)
            for i, it in enumerate((d.get("itens") or [])[:7]): cr.move_to(14, 46 + i * 20); cr.show_text("› " + str(it)[:34])
        elif t == "texto":
            txt = self.spec.get("texto") if self.spec["fonte"] == "texto_fixo" else d.get("texto", "")
            cr.select_font_face("Geist"); cr.set_font_size(15 if self.spec["fonte"] != "relogio" else 34); cr.set_source_rgb(*cor)
            linha, y = "", 52 if self.spec["fonte"] != "relogio" else 74
            for pal in str(txt or "").split():
                if cr.text_extents(linha + " " + pal).width > w - 28: cr.move_to(14, y); cr.show_text(linha); linha, y = pal, y + 19
                else: linha = (linha + " " + pal).strip()
            cr.move_to(14, y); cr.show_text(linha)
            if d.get("sub"): cr.set_font_size(11); cr.move_to(14, y + 18); cr.show_text(d["sub"])
        return False

class Motor:
    def __init__(self):
        self.abertos = {}; GLib.timeout_add_seconds(1, self.varrer)
    def posicionar(self):
        g = Gdk.Display.get_default().get_monitor(0).get_geometry(); pilhas = {}
        for wid, (win, mt) in sorted(self.abertos.items(), key=lambda kv: kv[1][0].spec.get("criado", 0)):
            if getattr(win, "posto", False): continue
            pos = win.spec.get("posicao", "sup-esq"); w, h = win.tam
            # o painel conky ocupa o canto superior direito: "sup-dir" começa abaixo dele
            y = pilhas.get(pos, 430 if pos in ("sup-dir", "centro-dir") else 70 if pos.startswith("sup") else g.height - 90 - h)
            x = 24 if pos.endswith("esq") else g.width - w - 24
            win.move(x, y); win.posto = True
            pilhas[pos] = y + h + 14 if not pos.startswith("inf") else y - h - 14
    def varrer(self):
        vistos = set()
        for f in glob.glob(os.path.join(DIRW, "*.json")):
            try:
                spec = V.validar_widget(json.load(open(f))); spec.update({k: v for k, v in json.load(open(f)).items() if k in ("id", "criado")})
            except Exception: continue
            wid = os.path.basename(f)[:-5]; vistos.add(wid); mt = os.path.getmtime(f)
            if wid in self.abertos and self.abertos[wid][1] == mt: continue
            if wid in self.abertos: self.abertos[wid][0].destroy()
            win = Widget(spec); win.show_all(); self.abertos[wid] = (win, mt)
        for wid in list(self.abertos):
            if wid not in vistos: self.abertos.pop(wid)[0].destroy()
        self.posicionar(); GLib.timeout_add_seconds(4, self.varrer); return False

if __name__ == "__main__":
    os.makedirs(DIRW, exist_ok=True); Motor(); Gtk.main()
