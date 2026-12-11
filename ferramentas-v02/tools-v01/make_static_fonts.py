#!/usr/bin/env python3
"""Gera instâncias estáticas (TTF) das fontes variáveis OFL do projeto.
Doto com pontos redondos (ROND=100). Necessário para GRUB (grub-mkfont), cairo/Conky e Plymouth."""
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
import os
SRC = "/workspace/distro-ia/fonte/fonts/"
OUT = os.path.join(os.path.dirname(__file__), "fonts-static")
os.makedirs(OUT, exist_ok=True)
JOBS = [
    ("Doto.ttf", "Doto", "Regular", {"ROND": 100, "wght": 500}, 400, False),
    ("Doto.ttf", "Doto", "Bold", {"ROND": 100, "wght": 850}, 700, True),
    ("Geist.ttf", "Geist", "Regular", {"wght": 400}, 400, False),
    ("Geist.ttf", "Geist", "Bold", {"wght": 650}, 700, True),
    ("GeistMono.ttf", "Geist Mono", "Regular", {"wght": 400}, 400, False),
    ("GeistMono.ttf", "Geist Mono", "Bold", {"wght": 700}, 700, True),
]
for src, fam, style, axes, wclass, bold in JOBS:
    f = TTFont(SRC + src)
    f = instancer.instantiateVariableFont(f, axes)
    name = f["name"]
    ps = (fam.replace(" ", "") + "-" + style)
    for rec in list(name.names):
        if rec.nameID in (1, 2, 4, 6, 16, 17, 3):
            name.removeNames(nameID=rec.nameID)
    for pid, eid, lid in ((3, 1, 0x409), (1, 0, 0)):
        name.setName(fam, 1, pid, eid, lid)
        name.setName(style, 2, pid, eid, lid)
        name.setName(f"{fam} {style}", 4, pid, eid, lid)
        name.setName(ps, 6, pid, eid, lid)
        name.setName(f"{ps};AGENTEOS", 3, pid, eid, lid)
    os2 = f["OS/2"]; os2.usWeightClass = wclass
    os2.fsSelection = (os2.fsSelection & ~0b1100001) | (0b100000 if bold else 0b1000000)
    f["head"].macStyle = 1 if bold else 0
    out = os.path.join(OUT, ps + ".ttf"); f.save(out); print(out)
