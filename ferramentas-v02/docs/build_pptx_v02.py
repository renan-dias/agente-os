#!/usr/bin/env python3
"""AGENTE/OS 0.2 — deck .pptx com capturas reais. Reaproveita a identidade da 0.1 (mono.py: Doto, Geist, grade de pontos, acento vermelho).
Cada slide é uma arte 1920x1080 renderizada (o visual não depende de fontes instaladas) + notas do apresentador editáveis."""
import sys, os, json
sys.path.insert(0, "/workspace/distro-ia/fonte")
from mono import *
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Emu
B = "/workspace/agenteos-v02"; OUT = f"{B}/entrega"; REND = f"{B}/src/docs/render"
os.makedirs(REND, exist_ok=True); os.makedirs(OUT, exist_ok=True)
K = 1; W, H = 1920, 1080
SLIDES = json.load(open(f"{B}/src/docs/slides.json", encoding="utf-8"))

def moldura(img, shot, box):
    x0, y0, x1, y1 = box
    im = Image.open(shot).convert("RGB"); im.thumbnail((x1 - x0, y1 - y0))
    x = x0 + (x1 - x0 - im.width) // 2; y = y0 + (y1 - y0 - im.height) // 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 10, y - 34, x + im.width + 10, y + im.height + 10], radius=16, fill=M["card"], outline=M["line"], width=2)
    for i, c in enumerate(((90, 90, 90), (90, 90, 90), M["red"])): d.ellipse([x + 6 + i * 22, y - 24, x + 20 + i * 22, y - 10], fill=c)
    img.paste(im, (x, y)); return (x, y, im.width, im.height)

def render(i, s):
    img = background(W, H, K, step=24); d = ImageDraw.Draw(img)
    spaced(d, (64, 58), f"AGENTE/OS 0.2  ·  {i:02d}/{len(SLIDES):02d}  ·  {s.get('rotulo','')}".upper(), MONO(15, 500), M["mid"], 0.14, "lm")
    if s.get("capa"):
        d.text((90, 430), "AGENTE/OS", font=DOT(190), fill=M["white"], anchor="lm")
        tw = d.textlength("AGENTE/OS", font=DOT(190)); d.ellipse([90 + tw + 18, 470, 90 + tw + 48, 500], fill=M["red"])
        d.text((96, 590), s["titulo"], font=SANS(44, 500), fill=M["white"], anchor="lm")
        for k, ln in enumerate(s.get("itens", [])): d.text((98, 670 + k * 46), ln, font=MONO(26, 500), fill=M["mid"], anchor="lm")
        if s.get("img"): moldura(img, f"{B}/{s['img']}", (1180, 260, 1840, 820))
    else:
        d.text((64, 150), s["titulo"], font=DOT(64), fill=M["white"], anchor="lm")
        largura_txt = 640 if s.get("img") else 1700
        y = 250
        for ln in s.get("itens", []):
            linhas = wrap(ln, SANS(27, 400), largura_txt - 40, d)
            d.ellipse([66, y + 12, 78, y + 24], fill=M["red"] if ln.startswith("!") else M["white"])
            for k, l in enumerate(linhas):
                d.text((96, y + k * 36), l.lstrip("!"), font=SANS(27, 400), fill=M["white"] if k == 0 else M["sec"] if "sec" in M else M["white"])
            y += 36 * len(linhas) + 22
        if s.get("img"): moldura(img, f"{B}/{s['img']}", (760, 210, 1860, 1010))
        if s.get("legenda"): spaced(d, (64, 1030), s["legenda"].upper(), MONO(14, 500), M["dim"], 0.1, "lm")
    p = f"{REND}/slide{i:02d}.png"; img.save(p); return p

prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
for i, s in enumerate(SLIDES, 1):
    png = render(i, s)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sl.shapes.add_picture(png, 0, 0, prs.slide_width, prs.slide_height)
    sl.notes_slide.notes_text_frame.text = s.get("notas", s["titulo"] + "\n" + "\n".join(x.lstrip("!") for x in s.get("itens", [])))
prs.save(f"{OUT}/AGENTE-OS_v0.2_Apresentacao.pptx"); print("pptx ok", len(SLIDES))
