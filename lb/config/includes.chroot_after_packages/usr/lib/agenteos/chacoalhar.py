#!/usr/bin/python3
"""AGENTE/OS 0.3 — "chacoalhe o mouse": detecta o gesto e abre a barra flutuante do agente.
Inspirado no Gemini do Googlebook: perguntar, recortar uma área da tela (OCR) ou capturar o bloco de
informação que está sob o cursor e mandar para o agente. `agenteos-barra` abre a barra direto (atalho Super+Espaço)."""
import os, sys, json, time, threading, subprocess, collections, urllib.request
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf, Gio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C

API = f"http://127.0.0.1:{C.PORTA_API}"
CSS = b"""
window.barra { background: transparent; }
.cartao { background: rgba(12,12,12,0.94); border: 1px solid rgba(255,255,255,0.14); border-radius: 26px; padding: 14px 16px; }
.titulo { font-family: "Doto"; font-weight: 900; font-size: 15px; color: #f5f5f5; letter-spacing: 2px; }
.rotulo { font-family: "Geist Mono"; font-size: 10px; color: #8a8a8a; letter-spacing: 1px; }
entry.prompt { background: #050505; color: #f5f5f5; border: 1px solid #2c2c2c; border-radius: 18px; padding: 10px 14px; font-family: "Geist"; font-size: 15px; caret-color: #E8302A; }
entry.prompt:focus { border-color: #f5f5f5; }
button.chip { background: #141414; color: #e8e8e8; border: 1px solid #2c2c2c; border-radius: 999px; padding: 4px 12px; font-family: "Geist Mono"; font-size: 11px; }
button.chip:hover { background: #f5f5f5; color: #050505; }
button.chip.ativo { background: #f5f5f5; color: #050505; }
button.redondo { border-radius: 999px; min-width: 34px; min-height: 34px; padding: 0; background: #141414; border: 1px solid #2c2c2c; color: #f5f5f5; }
button.enviar { background: #f5f5f5; color: #050505; border-radius: 999px; padding: 4px 16px; font-family: "Geist"; font-weight: 700; }
.resposta { color: #ececec; font-family: "Geist"; font-size: 14px; }
.anexo { background: #0a0a0a; border: 1px dashed #3a3a3a; border-radius: 14px; padding: 8px; color: #bdbdbd; font-family: "Geist Mono"; font-size: 11px; }
.ponto { color: #E8302A; font-size: 16px; }
window.destaque { background: transparent; }
.moldura { border: 3px solid #E8302A; border-radius: 10px; background: rgba(232,48,42,0.10); }
"""

def api(caminho, dados=None, timeout=600):
    req = urllib.request.Request(API + caminho, data=json.dumps(dados).encode() if dados is not None else None,
                                 headers={"Content-Type": "application/json", "X-AgenteOS": "1"})
    with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read())

class Destaque(Gtk.Window):
    """Moldura vermelha rápida em volta do bloco capturado."""
    def __init__(self, x, y, l, a):
        super().__init__(type=Gtk.WindowType.POPUP); self.get_style_context().add_class("destaque")
        v = self.get_screen().get_rgba_visual()
        if v: self.set_visual(v)
        self.set_app_paintable(True); self.move(x - 6, y - 6); self.set_default_size(l + 12, a + 12)
        b = Gtk.Box(); b.get_style_context().add_class("moldura"); self.add(b); self.show_all()
        GLib.timeout_add(900, self.destroy)

class Barra(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AGENTE/OS · barra"); self.app = app
        self.get_style_context().add_class("barra")
        self.set_decorated(False); self.set_keep_above(True); self.set_skip_taskbar_hint(True); self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.DIALOG); self.set_default_size(720, -1); self.set_resizable(False)
        v = self.get_screen().get_rgba_visual()
        if v: self.set_visual(v)
        self.set_app_paintable(True)
        self.contexto = None; self.janela_alvo = None; self.ponteiro = (0, 0); self.modo = "rapido"
        c = C.ler(); self.nome = c["nome"]
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); card.get_style_context().add_class("cartao"); self.add(card)
        topo = Gtk.Box(spacing=8)
        logo = Gtk.Image()
        try: logo.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(os.path.join(C.LOGOS, f"{c['logo']}-48.png"), 28, 28))
        except Exception: pass
        t = Gtk.Label(label=self.nome.upper()); t.get_style_context().add_class("titulo")
        dica = Gtk.Label(label="ENTER ENVIA · ESC FECHA"); dica.get_style_context().add_class("rotulo")
        topo.pack_start(logo, False, False, 0); topo.pack_start(t, False, False, 0); topo.pack_end(dica, False, False, 0)
        card.pack_start(topo, False, False, 0)
        linha = Gtk.Box(spacing=8)
        self.entrada = Gtk.Entry(); self.entrada.get_style_context().add_class("prompt"); self.entrada.set_hexpand(True)
        self.entrada.set_placeholder_text(f"Pergunte ao {self.nome}, peça um texto, um resumo, uma resposta…")
        self.entrada.connect("activate", lambda *_: self.enviar())
        mic = Gtk.Button(label="◉"); mic.get_style_context().add_class("redondo"); mic.set_tooltip_text("Falar (whisper.cpp)"); mic.connect("clicked", lambda *_: self.ouvir())
        env = Gtk.Button(label="Enviar"); env.get_style_context().add_class("enviar"); env.connect("clicked", lambda *_: self.enviar())
        linha.pack_start(self.entrada, True, True, 0); linha.pack_start(mic, False, False, 0); linha.pack_start(env, False, False, 0)
        card.pack_start(linha, False, False, 0)
        chips = Gtk.Box(spacing=6)
        for rot, fn, dica_ in (("✂ RECORTAR ÁREA", self.recortar, "Selecione uma área: o texto é lido por OCR"),
                               ("▦ CAPTURAR BLOCO", self.capturar_bloco, "Pega o bloco de texto que estava sob o cursor"),
                               ("▭ TELA INTEIRA", self.tela_inteira, "Lê a tela toda")):
            b = Gtk.Button(label=rot); b.get_style_context().add_class("chip"); b.set_tooltip_text(dica_); b.connect("clicked", lambda _b, f=fn: f()); chips.pack_start(b, False, False, 0)
        self.b_rapido = Gtk.Button(label="RÁPIDO"); self.b_agente = Gtk.Button(label="AGENTE")
        for b, m in ((self.b_agente, "agente"), (self.b_rapido, "rapido")):
            b.get_style_context().add_class("chip"); b.connect("clicked", lambda _b, mm=m: self.set_modo(mm)); chips.pack_end(b, False, False, 0)
        self.b_rapido.set_tooltip_text("Escrita e conversa direto no LLM (rápido)")
        self.b_agente.set_tooltip_text("Núcleo com ferramentas: navegador, mouse, agenda, arquivos (mais lento)")
        card.pack_start(chips, False, False, 0)
        self.anexo = Gtk.Box(spacing=8); self.anexo.get_style_context().add_class("anexo"); self.anexo_img = Gtk.Image(); self.anexo_txt = Gtk.Label(xalign=0)
        self.anexo_txt.set_line_wrap(True); self.anexo_txt.set_max_width_chars(70); self.anexo_txt.set_lines(3); self.anexo_txt.set_ellipsize(3)
        tira = Gtk.Button(label="×"); tira.get_style_context().add_class("redondo"); tira.connect("clicked", lambda *_: self.limpar_anexo())
        self.anexo.pack_start(self.anexo_img, False, False, 0); self.anexo.pack_start(self.anexo_txt, True, True, 0); self.anexo.pack_end(tira, False, False, 0)
        card.pack_start(self.anexo, False, False, 0)
        self.rolagem = Gtk.ScrolledWindow(); self.rolagem.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC); self.rolagem.set_min_content_height(10); self.rolagem.set_max_content_height(320); self.rolagem.set_propagate_natural_height(True)
        self.resposta = Gtk.Label(xalign=0, yalign=0); self.resposta.set_line_wrap(True); self.resposta.set_selectable(True); self.resposta.get_style_context().add_class("resposta"); self.resposta.set_max_width_chars(80)
        self.rolagem.add(self.resposta); card.pack_start(self.rolagem, True, True, 0)
        self.acoes = Gtk.Box(spacing=6)
        for rot, fn in (("COPIAR", self.copiar), ("FALAR", self.falar), ("INSERIR NA JANELA", self.inserir)):
            b = Gtk.Button(label=rot); b.get_style_context().add_class("chip"); b.connect("clicked", lambda _b, f=fn: f()); self.acoes.pack_start(b, False, False, 0)
        self.status = Gtk.Label(label=""); self.status.get_style_context().add_class("rotulo"); self.acoes.pack_end(self.status, False, False, 0)
        card.pack_start(self.acoes, False, False, 0)
        self.connect("key-press-event", self.tecla); self.connect("delete-event", lambda *_: (self.hide(), True)[1])
        self.connect("focus-out-event", lambda *_: None)
        self.set_modo("rapido")

    def set_modo(self, m):
        self.modo = m
        for b, mm in ((self.b_rapido, "rapido"), (self.b_agente, "agente")):
            (b.get_style_context().add_class if mm == m else b.get_style_context().remove_class)("ativo")

    def tecla(self, w, e):
        if e.keyval == Gdk.KEY_Escape: self.hide(); return True
        return False

    def mostrar(self, x=None, y=None):
        try:
            self.janela_alvo = subprocess.run(["xdotool", "getactivewindow"], capture_output=True, text=True, timeout=3).stdout.strip()
            p = subprocess.run(["xdotool", "getmouselocation", "--shell"], capture_output=True, text=True, timeout=3).stdout
            d = dict(l.split("=") for l in p.splitlines() if "=" in l); self.ponteiro = (int(d["X"]), int(d["Y"]))
        except Exception: pass
        scr = Gdk.Screen.get_default(); W, Hh = scr.get_width(), scr.get_height()
        px, py = self.ponteiro; x = max(20, min(W - 740, px - 360)); y = max(40, min(Hh - 420, py + 24))
        self.move(x, y); self.show_all()   # show_all: sem isso o cartão nunca aparecia (janela transparente vazia)
        self.resposta.set_text(""); self.rolagem.hide(); self.acoes.hide()
        if not self.contexto: self.anexo.hide()
        self.present_with_time(Gtk.get_current_event_time() or 0); self.entrada.grab_focus()
        GLib.timeout_add(120, lambda: (self.get_window() and self.get_window().focus(0), False)[1])
        C.evento("olho", "info", "barra aberta (chacoalhar)")

    def anexar(self, texto, png=None):
        self.contexto = texto
        if png:
            try: self.anexo_img.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(png, 120, 70, True))
            except Exception: self.anexo_img.clear()
        else: self.anexo_img.clear()
        self.anexo_txt.set_text(("TEXTO CAPTURADO · " + texto) if texto else "nenhum texto reconhecido nessa área")
        self.anexo.show_all()

    def limpar_anexo(self): self.contexto = None; self.anexo.hide()

    def _fora(self, fn):
        self.hide()
        def run():
            time.sleep(0.35)
            try: r = fn()
            except Exception as e: r = ("", None, str(e))
            GLib.idle_add(self._volta, r)
        threading.Thread(target=run, daemon=True).start()

    def _volta(self, r):
        texto, png, erro = r
        self.mostrar_sem_mover()
        if erro: self.status.set_text(erro[:60]); self.acoes.show_all()
        else: self.anexar(texto, png)
        return False

    def mostrar_sem_mover(self):
        self.show(); self.present(); self.entrada.grab_focus()

    def recortar(self):
        def fn():
            png = f"/tmp/agenteos-recorte-{os.getuid()}.png"
            C.evento("olho", "executando", "recorte de área")
            r = subprocess.run(["maim", "-s", "-u", "-b", "2", "-c", "0.91,0.19,0.16,0.9", png], timeout=120)
            if r.returncode != 0: return ("", None, "recorte cancelado")
            txt = subprocess.run(["tesseract", png, "-", "-l", "por+eng", "--psm", "6"], capture_output=True, text=True, timeout=120).stdout.strip()
            C.evento("olho", "fim", f"OCR: {txt[:80]}"); return (" ".join(txt.split()), png, None)
        self._fora(fn)

    def capturar_bloco(self):
        px, py = self.ponteiro
        def fn():
            import controle as K
            C.evento("olho", "executando", f"capturando bloco em ({px},{py})")
            png = K.tela(); bs = K.blocos(png)
            if not bs: return ("", None, "nenhum texto na tela")
            dentro = [b for b in bs if b["x"] - 12 <= px <= b["x"] + b["l"] + 12 and b["y"] - 12 <= py <= b["y"] + b["a"] + 12]
            b = dentro[0] if dentro else min(bs, key=lambda b: (b["x"] + b["l"] / 2 - px) ** 2 + (b["y"] + b["a"] / 2 - py) ** 2)
            GLib.idle_add(lambda: (Destaque(b["x"], b["y"], b["l"], b["a"]), False)[1])
            recorte = f"/tmp/agenteos-bloco-{os.getuid()}.png"
            subprocess.run(["maim", "-u", "-g", f"{b['l'] + 8}x{b['a'] + 8}+{max(0, b['x'] - 4)}+{max(0, b['y'] - 4)}", recorte], timeout=20)
            C.evento("olho", "fim", f"bloco: {b['texto'][:80]}"); return (b["texto"], recorte, None)
        self._fora(fn)

    def tela_inteira(self):
        def fn():
            import controle as K
            C.evento("olho", "executando", "lendo a tela inteira"); png = K.tela()
            txt = subprocess.run(["tesseract", png, "-", "-l", "por+eng"], capture_output=True, text=True, timeout=180).stdout
            C.evento("olho", "fim", "tela lida"); return (" ".join(txt.split())[:6000], png, None)
        self._fora(fn)

    def ouvir(self):
        self.status.set_text("OUVINDO 5 S…"); self.acoes.show_all()
        def run():
            try: t = api("/api/voz/ouvir", {"segundos": 5}, timeout=120)["texto"]
            except Exception as e: t = ""; GLib.idle_add(self.status.set_text, "erro no microfone")
            GLib.idle_add(lambda: (self.entrada.set_text(t), self.status.set_text(""), False)[2])
        threading.Thread(target=run, daemon=True).start()

    def enviar(self):
        txt = self.entrada.get_text().strip()
        if not txt and not self.contexto: return
        if not txt: txt = "Explique ou resuma esse texto."
        self.rolagem.show_all(); self.acoes.show_all(); self.resposta.set_text("…"); self.status.set_text("PENSANDO · " + ("NÚCLEO" if self.modo == "agente" else "LLM"))
        ctx = self.contexto; modo = self.modo
        def run():
            try:
                r = api("/api/conversar", {"texto": txt, "contexto": ctx, "modo": modo})
                saida, via = r.get("texto") or r.get("erro", "sem resposta"), r.get("via", "")
            except Exception as e: saida, via = f"O serviço do agente não respondeu ({e}).", ""
            GLib.idle_add(self._resposta, saida, via)
        threading.Thread(target=run, daemon=True).start()
        self._pontos = 0; GLib.timeout_add(350, self._anima)

    def _anima(self):
        if self.resposta.get_text().startswith("…") or self.resposta.get_text() in ("", "·", "··", "···"):
            self._pontos = (self._pontos + 1) % 4; self.resposta.set_text("…" + "●" * self._pontos); return True
        return False

    def _resposta(self, txt, via):
        self.resposta.set_text(txt); self.status.set_text(f"VIA {via.upper()}" if via else ""); return False

    def copiar(self):
        Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(self.resposta.get_text(), -1); self.status.set_text("COPIADO")

    def falar(self):
        try: api("/api/voz/falar", {"texto": self.resposta.get_text()}, timeout=5)
        except Exception: pass

    def inserir(self):
        txt = self.resposta.get_text(); alvo = self.janela_alvo; self.hide()
        def run():
            time.sleep(0.3)
            if alvo: subprocess.run(["xdotool", "windowactivate", "--sync", alvo], timeout=5)
            subprocess.run(["xdotool", "type", "--delay", "8", "--", txt], timeout=300)
            C.evento("maos", "fim", "texto inserido na janela")
        threading.Thread(target=run, daemon=True).start()

class Detector(threading.Thread):
    """Lê o ponteiro ~60x/s; 4+ inversões rápidas de direção na horizontal = chacoalhada."""
    def __init__(self, cb):
        super().__init__(daemon=True); self.cb = cb
    def run(self):
        from Xlib import display
        d = display.Display(); raiz = d.screen().root
        amostras = collections.deque(maxlen=90); ultimo = 0
        while True:
            time.sleep(1 / 60)
            cfg = C.ler()["chacoalhar"]
            if not cfg.get("ativo", True): time.sleep(1); continue
            s = int(cfg.get("sensibilidade", 5)); min_seg = 110 - s * 9; min_total = 900 - s * 60
            try: p = raiz.query_pointer(); x = p.root_x
            except Exception: time.sleep(1); continue
            t = time.time(); amostras.append((t, x))
            while amostras and t - amostras[0][0] > 0.9: amostras.popleft()
            if t - ultimo < 2.0 or len(amostras) < 10: continue
            inv = 0; total = 0; direcao = 0; seg = 0; px = amostras[0][1]
            for _, xx in list(amostras)[1:]:
                dx = xx - px; px = xx
                if dx == 0: continue
                total += abs(dx); sd = 1 if dx > 0 else -1
                if sd == direcao: seg += abs(dx)
                else:
                    if direcao != 0 and seg >= min_seg: inv += 1
                    direcao = sd; seg = abs(dx)
            if inv >= 4 and total >= min_total:
                ultimo = t; amostras.clear(); GLib.idle_add(self.cb)

class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.agenteos.Barra", flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.barra = None; self.detector = False
    def do_startup(self):
        Gtk.Application.do_startup(self)
        prov = Gtk.CssProvider(); prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.barra = Barra(self); self.hold()
    def do_command_line(self, cl):
        args = cl.get_arguments()[1:]
        if "--detector" in args and not self.detector:
            self.detector = True; Detector(self.abrir).start()
        if "--abrir" in args or not args: self.abrir()
        return 0
    def abrir(self):
        if self.barra.get_visible(): self.barra.hide()
        else: self.barra.mostrar()
        return False

if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
