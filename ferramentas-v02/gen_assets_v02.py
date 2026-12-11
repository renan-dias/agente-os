#!/usr/bin/env python3
"""AGENTE/OS 0.2 — assets novos (reaproveita a identidade do gen_assets.py da 0.1):
ícones dos apps agênticos, fundo da sessão de instalação, slides do Calamares 0.2 e ícone da barra."""
import os, sys, math
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "tools-v01"))
import gen_assets as G
R = os.path.join(AQUI, "..", "..", "lb", "config", "includes.chroot_after_packages")
_g = G._g

def g_agentes():
    im, d = _g(15)
    for cx in (3, 7, 11):
        d.ellipse([cx - 2, 2, cx + 2, 6], outline=255); d.arc([cx - 3, 8, cx + 3, 16], 180, 360, fill=255)
    return im
def g_pixel():
    im, d = _g(15); d.rectangle([4, 1, 10, 6], outline=255); d.point((6, 3), fill=255); d.point((8, 3), fill=255)
    d.rectangle([5, 7, 9, 11], fill=255); d.line([(3, 8), (3, 10)], fill=255); d.line([(11, 8), (11, 10)], fill=255)
    d.line([(5, 12), (5, 14)], fill=255); d.line([(9, 12), (9, 14)], fill=255); return im
def g_chip():
    im, d = _g(15); d.rectangle([3, 3, 11, 11], outline=255); d.rectangle([6, 6, 8, 8], fill=255)
    for k in (5, 7, 9):
        d.line([(k, 0), (k, 2)], fill=255); d.line([(k, 12), (k, 14)], fill=255); d.line([(0, k), (2, k)], fill=255); d.line([(12, k), (14, k)], fill=255)
    return im
def g_relogio():
    im, d = _g(15); d.ellipse([1, 1, 13, 13], outline=255); d.line([(7, 3), (7, 7), (10, 9)], fill=255); return im
def g_loop():
    im, d = _g(15); d.arc([1, 2, 13, 12], 200, 340, fill=255); d.arc([1, 2, 13, 12], 20, 160, fill=255)
    d.polygon([(12, 4), (14, 7), (10, 7)], fill=255); d.polygon([(2, 10), (0, 7), (4, 7)], fill=255); return im
def g_brilho():
    im, d = _g(15); d.polygon([(7, 0), (9, 5), (14, 7), (9, 9), (7, 14), (5, 9), (0, 7), (5, 5)], fill=255); return im
def g_sliders():
    im, d = _g(15)
    for y, x in ((3, 9), (7, 4), (11, 10)):
        d.line([(1, y), (13, y)], fill=255); d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=255)
    return im
def g_finder():
    im, d = _g(15); d.rounded_rectangle([1, 1, 13, 13], radius=3, outline=255); d.line([(7, 1), (6, 7), (8, 8), (7, 13)], fill=255)
    d.point((4, 5), fill=255); d.point((10, 5), fill=255); d.arc([3, 6, 11, 12], 20, 160, fill=255); return im
def g_web_agente():
    im, d = _g(15); d.ellipse([0, 0, 11, 11], outline=255); d.line([(0, 5), (11, 5)], fill=255); d.ellipse([3, 0, 8, 11], outline=255)
    d.polygon([(8, 8), (14, 11), (11, 12), (10, 14)], fill=255); return im
def g_onda():
    im, d = _g(15)
    for x, h in ((1, 2), (3, 4), (5, 6), (7, 3), (9, 6), (11, 4), (13, 2)): d.line([(x, 7 - h), (x, 7 + h)], fill=255)
    return im
NOVOS = {"agenteos-agentes": (g_agentes, False), "agenteos-pixel": (g_pixel, False), "agenteos-modelos": (g_chip, False),
         "agenteos-tarefas": (g_relogio, False), "agenteos-rotinas": (g_loop, False), "agenteos-aprendizado": (g_brilho, False),
         "agenteos-perfis": (g_sliders, False), "agenteos-config": (G.X["gear"], False), "agenteos-finder": (g_finder, False),
         "agenteos-navegador-agentico": (g_web_agente, True), "agenteos-barra": (g_onda, True), "agenteos-central": (G.X["logo"], True),
         "agenteos-agenda": (G.X["calendar"], False), "chromium": (G.X["globe"], False), "org.xfce.thunar": (g_finder, False),
         "system-file-manager": (g_finder, False), "thunar": (g_finder, False)}

def icone(fn, size, vermelho):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([1, 1, size - 2, size - 2], fill=G.CARD + (255,), outline=(60, 60, 60, 255), width=max(1, size // 64))
    pitch = size * .58 / 15; x0 = (size - pitch * 15) / 2
    G.dots_from_mask(im, fn(), (x0, x0), pitch, on=G.WHITE + (255,), ratio=.42)
    if vermelho and size >= 22:
        r = size * .06; cx, cy = size * .79, size * .21; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=G.RED + (255,))
    return im

def icones():
    base = f"{R}/usr/share/icons/AgenteOS-Dots"
    for s in [16, 22, 24, 32, 48, 64, 128, 256]:
        dd = G.mk(f"{base}/{s}x{s}/apps")
        for nome, (fn, verm) in NOVOS.items(): icone(fn, s, verm).save(f"{dd}/{nome}.png")
    # folha de contato para a documentação
    folha = Image.new("RGB", (len(NOVOS) * 140 + 40, 200), G.BG); d = ImageDraw.Draw(folha)
    for i, (nome, (fn, verm)) in enumerate(NOVOS.items()):
        folha.paste(icone(fn, 112, verm), (30 + i * 140, 20), icone(fn, 112, verm))
        d.text((86 + i * 140, 160), nome.replace("agenteos-", ""), font=G.font("GeistMono-Regular.ttf", 13), fill=(160, 160, 160), anchor="mm")
    return folha

def fundo_instalador():
    W, H = 1920, 1080; im = G.wallpaper(W, H, with_text=False); d = ImageDraw.Draw(im)
    d.text((140, 380), "AGENTE/OS", font=G.font("Doto-Bold.ttf", 150), fill=G.WHITE, anchor="lm")
    d.text((146, 490), "Instalação — o sistema agêntico é configurado depois, no primeiro login.", font=G.font("Geist-Regular.ttf", 34), fill=G.DIM, anchor="lm")
    d.text((146, 560), "1  instale       2  reinicie       3  dê vida ao seu agente", font=G.font("GeistMono-Regular.ttf", 26), fill=(120, 120, 120), anchor="lm")
    d.ellipse([146, 620, 162, 636], fill=G.RED)
    im.save(f"{R}/usr/share/backgrounds/agenteos/agenteos-instalador.png")

def slides():
    dst = f"{R}/etc/calamares/branding/agenteos"
    S = [("01", "INSTALAÇÃO", "Primeiro o Linux. Este instalador só copia\no sistema para o disco — nada de IA aqui."),
         ("02", "DEPOIS", "No primeiro login do sistema instalado,\na configuração agêntica dá vida ao agente."),
         ("03", "NÚCLEO", "Um agente nativo (fork do OpenClaw) roda\ncomo serviço: voz, escrita, mouse e web."),
         ("04", "MODELOS", "LLM local (llama.cpp) já incluso. Baixe\noutros do Hugging Face ou use a nuvem."),
         ("05", "CHACOALHE", "Chacoalhe o mouse em qualquer lugar:\nprompt, recorte de tela e captura de bloco.")]
    for i, (num, tit, txt) in enumerate(S, 1):
        im = G.dotgrid(800, 440, step=22, r=1.2, col=(24, 24, 24)); d = ImageDraw.Draw(im)
        d.text((48, 60), num, font=G.font("Doto-Bold.ttf", 90), fill=(70, 70, 70), anchor="lm")
        d.text((48, 170), tit, font=G.font("Doto-Bold.ttf", 58), fill=G.WHITE, anchor="lm")
        d.multiline_text((50, 240), txt, font=G.font("Geist-Regular.ttf", 26), fill=(178, 178, 178), spacing=10)
        d.ellipse([740, 40, 756, 56], fill=G.RED if i == 1 else (60, 60, 60))
        im.save(f"{dst}/slide{i}.png")

if __name__ == "__main__":
    folha = icones(); fundo_instalador(); slides()
    os.makedirs(os.path.join(AQUI, "..", "..", "capturas"), exist_ok=True)
    folha.save(os.path.join(AQUI, "..", "..", "capturas", "00-icones-v02.png")); print("assets 0.2 ok")
