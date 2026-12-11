#!/usr/bin/python3
"""AGENTE/OS 0.3 — tela travada do primeiro boot: "Estamos trabalhando". Cobre a tela inteira, prende teclado e mouse
e mostra o progresso do montador. No fim, reinicia o computador sozinho; no próximo boot o sistema está pronto."""
import json, time, urllib.request, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib

API = "http://127.0.0.1:7700"
CSS = b"""
window { background: #000; }
.rot { font-family: 'Space Mono', monospace; font-size: 13px; color: #888; letter-spacing: 3px; }
.titulo { font-family: 'Doto', 'Space Mono', monospace; font-weight: 900; font-size: 64px; color: #fff; }
.sub { font-family: 'Geist', sans-serif; font-size: 17px; color: #bbb; }
.passo { font-family: 'Space Mono', monospace; font-size: 14px; color: #777; }
.passo.feito { color: #e8e8e8; } .passo.rodando { color: #ff2d2d; } .passo.falhou { color: #ff8a00; }
progressbar trough { background: #1a1a1a; min-height: 6px; border-radius: 3px; }
progressbar progress { background: #ff2d2d; min-height: 6px; border-radius: 3px; }
"""

def api(p, d=None):
    req = urllib.request.Request(API + p, data=json.dumps(d).encode() if d is not None else None,
                                 headers={"Content-Type": "application/json", "X-AgenteOS": "1"})
    with urllib.request.urlopen(req, timeout=4) as r: return json.loads(r.read())

class Trava(Gtk.Window):
    def __init__(self):
        super().__init__(title="AGENTE/OS — estamos trabalhando")
        prov = Gtk.CssProvider(); prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_decorated(False); self.set_keep_above(True); self.set_skip_taskbar_hint(True); self.stick()
        self.set_type_hint(Gdk.WindowTypeHint.SPLASHSCREEN)
        self.connect("delete-event", lambda *a: True)          # não fecha
        caixa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        caixa.set_size_request(720, -1)
        for txt, cls in (("AGENTE/OS 0.3 · PRIMEIRO BOOT", "rot"), ("Estamos trabalhando.", "titulo"),
                         ("Montando o sistema com o que você escolheu. Não desligue o computador — no fim ele reinicia sozinho e já volta pronto.", "sub")):
            l = Gtk.Label(label=txt, xalign=0, wrap=True); l.get_style_context().add_class(cls); caixa.pack_start(l, False, False, 0)
        self.barra = Gtk.ProgressBar(); caixa.pack_start(self.barra, False, False, 10)
        self.lista = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); caixa.pack_start(self.lista, False, False, 0)
        self.rodape = Gtk.Label(label="", xalign=0); self.rodape.get_style_context().add_class("rot"); caixa.pack_start(self.rodape, False, False, 16)
        self.add(caixa); self.fim = None; self.t0 = time.time()
        self.connect("realize", lambda *_: None); self.fullscreen(); self.show_all()
        GLib.timeout_add(400, self.prender); GLib.timeout_add(1500, self.atualizar)

    def prender(self):
        w = self.get_window()
        if not w: return True
        seat = Gdk.Display.get_default().get_default_seat()
        st = seat.grab(w, Gdk.SeatCapabilities.ALL, True, None, None, None)
        if st != Gdk.GrabStatus.SUCCESS: return True             # tenta até conseguir (o OOBE pode estar fechando)
        self.present(); return False

    def atualizar(self):
        try: e = api("/api/v3/primeiro-boot")
        except Exception: self.rodape.set_text("esperando o agenteosd…"); return True
        for c in self.lista.get_children(): self.lista.remove(c)
        passos = e.get("passos", []); feitos = sum(1 for p in passos if p["estado"] in ("feito", "falhou"))
        for p in passos:
            ic = {"feito": "■", "rodando": "▶", "falhou": "!", "pendente": "·"}.get(p["estado"], "·")
            l = Gtk.Label(label=f"{ic}  {p['nome']}{'  —  ' + p['det'] if p.get('det') else ''}", xalign=0, ellipsize=3)
            l.get_style_context().add_class("passo"); l.get_style_context().add_class(p["estado"]); self.lista.pack_start(l, False, False, 0)
        self.lista.show_all()
        self.barra.set_fraction(feitos / len(passos) if passos else 0.02)
        mins = int((time.time() - self.t0) // 60)
        if e.get("estado") == "concluido":
            if self.fim is None: self.fim = time.time() + 12
            falta = int(self.fim - time.time())
            self.rodape.set_text(f"TUDO PRONTO{' (com avisos)' if any(p['estado'] == 'falhou' for p in passos) else ''} · REINICIANDO EM {max(0, falta)} S")
            if falta <= 0:
                try: api("/api/v3/reiniciar", {})
                except Exception: pass
                return False
        else:
            self.rodape.set_text(f"{feitos}/{len(passos)} ETAPAS · {mins} MIN")
        return True

if __name__ == "__main__":
    Trava(); Gtk.main()
