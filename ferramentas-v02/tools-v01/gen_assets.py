#!/usr/bin/env python3
"""Gera todos os assets visuais do AGENTE/OS (originais, monocromáticos, estilo matriz de pontos).
Saída: config/includes.chroot_after_packages (R) e config/bootloaders/grub-pc (G)."""
import os, sys, math, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/workspace/distro-ia/fonte")
from glyphs import ALL as GL, _g  # glyphs 15x15 originais do projeto

BUILD = os.path.join(HERE, "..", "build", "config")
R = os.path.join(BUILD, "includes.chroot_after_packages")
G = os.path.join(BUILD, "bootloaders", "grub-pc")
FS = os.path.join(HERE, "fonts-static")
BG = (5, 5, 5); CARD = (17, 17, 17); LINE = (42, 42, 42); OFF = (40, 40, 40)
DIM = (128, 128, 128); WHITE = (245, 245, 245); RED = (232, 48, 42)

def mk(p): os.makedirs(p, exist_ok=True); return p
def font(name, size): return ImageFont.truetype(os.path.join(FS, name), size)

def dotgrid(W, H, step=24, r=1.3, col=(24, 24, 24), bg=BG):
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    y = step / 2
    while y < H:
        x = step / 2
        while x < W:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col); x += step
        y += step
    return im

def dots_from_mask(img, mask, xy, pitch, on=WHITE, off=None, ratio=0.38, red=None):
    d = ImageDraw.Draw(img); x0, y0 = xy; w, h = mask.size; rr = pitch * ratio
    for y in range(h):
        for x in range(w):
            cx, cy = x0 + x * pitch + pitch / 2, y0 + y * pitch + pitch / 2
            v = mask.getpixel((x, y))
            if v > 110:
                col = red if (red and (x, y) in red) else on
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
            elif off:
                d.ellipse([cx - rr * .42, cy - rr * .42, cx + rr * .42, cy + rr * .42], fill=off)

def hires_mask(n, drawfn, ss=12):
    big = Image.new("L", (n * ss, n * ss), 0); drawfn(ImageDraw.Draw(big), n * ss)
    return big.resize((n, n), Image.BOX).point(lambda v: 255 if v > 90 else 0)

# ---------------- 6 logos do agente ----------------
def L_orbe(d, S):
    w = S * .07
    d.ellipse([S*.12, S*.12, S*.88, S*.88], outline=255, width=int(w)); d.ellipse([S*.38, S*.38, S*.62, S*.62], fill=255)
def L_faisca(d, S):
    c = S / 2
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2; r = S * .44 if i % 2 == 0 else S * .11
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=255)
def L_rosto(d, S):
    d.rounded_rectangle([S*.1, S*.14, S*.9, S*.86], radius=S*.2, outline=255, width=int(S*.07))
    d.ellipse([S*.3, S*.36, S*.42, S*.48], fill=255); d.ellipse([S*.58, S*.36, S*.7, S*.48], fill=255)
    d.arc([S*.3, S*.42, S*.7, S*.72], 20, 160, fill=255, width=int(S*.07))
def L_onda(d, S):
    hs = [.18, .38, .62, .82, .62, .38, .18]
    bw = S * .075; gap = (S * .8 - bw * 7) / 6
    for i, h in enumerate(hs):
        x = S * .1 + i * (bw + gap); hh = S * h * .9
        d.rounded_rectangle([x, S/2 - hh/2, x + bw, S/2 + hh/2], radius=bw/2, fill=255)
def L_no(d, S):
    P = [(S*.5, S*.16), (S*.18, S*.78), (S*.82, S*.78)]
    for a in range(3):
        d.line([P[a], P[(a+1) % 3]], fill=255, width=int(S*.06))
    for (x, y) in P: d.ellipse([x - S*.13, y - S*.13, x + S*.13, y + S*.13], fill=255)
    d.ellipse([S*.42, S*.5, S*.58, S*.66], fill=255)
def L_olho(d, S):
    d.chord([S*.06, S*.24, S*.94, S*.98], 200, 340, fill=255); d.chord([S*.06, S*.02, S*.94, S*.76], 20, 160, fill=255)
    d.ellipse([S*.2, S*.3, S*.8, S*.7], fill=0); d.ellipse([S*.36, S*.36, S*.64, S*.64], fill=255)
LOGOS = [("orbe", "Órbita", L_orbe), ("faisca", "Faísca", L_faisca), ("rosto", "Rosto", L_rosto),
         ("onda", "Onda de voz", L_onda), ("no", "Nós", L_no), ("olho", "Olho", L_olho)]

def logo_badge(fn, size=512, n=19, red_dot=True, bg=True):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg:
        d.ellipse([2, 2, size - 3, size - 3], fill=CARD + (255,), outline=LINE + (255,), width=max(2, size // 128))
    mask = hires_mask(n, fn)
    pitch = size * .62 / n; x0 = (size - pitch * n) / 2
    dots_from_mask(im, mask, (x0, x0), pitch, on=WHITE + (255,), off=(OFF + (255,)) if bg else None)
    if red_dot:
        r = size * .035; cx, cy = size * .80, size * .20
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED + (255,))
    return im

# ---------------- ícones de apps (tema AgenteOS-Dots) ----------------
def g_terminal():
    im, d = _g(15); d.line([(2, 4), (6, 7), (2, 10)], fill=255); d.line([(8, 11), (13, 11)], fill=255); return im
def g_pie():
    im, d = _g(15); d.ellipse([1, 1, 13, 13], outline=255); d.pieslice([1, 1, 13, 13], -90, 30, fill=255); return im
def g_pencil():
    im, d = _g(15); d.rectangle([2, 1, 10, 13], outline=255); d.line([(4, 4), (8, 4)], fill=255); d.line([(4, 7), (8, 7)], fill=255); d.line([(9, 12), (14, 7)], fill=255); return im
def g_pdf():
    im, d = _g(15); d.polygon([(2, 1), (9, 1), (12, 4), (12, 13), (2, 13)], outline=255); d.line([(4, 7), (10, 7)], fill=255); d.line([(4, 10), (8, 10)], fill=255); return im
def g_calc():
    im, d = _g(15); d.rectangle([2, 1, 12, 13], outline=255); d.rectangle([4, 3, 10, 5], fill=255)
    for y in (8, 11):
        for x in (4, 7, 10): d.point((x, y), fill=255)
    return im
def g_image():
    im, d = _g(15); d.rectangle([1, 2, 13, 12], outline=255); d.polygon([(2, 11), (6, 6), (9, 9), (11, 7), (13, 11)], fill=255); d.point((10, 4), fill=255); return im
def g_box():
    im, d = _g(15); d.rectangle([1, 4, 13, 13], outline=255); d.line([(1, 4), (4, 1), (10, 1), (13, 4)], fill=255); d.line([(5, 7), (9, 7)], fill=255); return im
def g_monitor():
    im, d = _g(15); d.rectangle([1, 2, 13, 10], outline=255); d.line([(7, 10), (7, 12)], fill=255); d.line([(4, 13), (10, 13)], fill=255)
    d.line([(3, 8), (5, 6), (7, 7), (11, 4)], fill=255); return im
def g_shot():
    im, d = _g(15); d.line([(1, 4), (1, 1), (4, 1)], fill=255); d.line([(10, 1), (13, 1), (13, 4)], fill=255)
    d.line([(1, 10), (1, 13), (4, 13)], fill=255); d.line([(10, 13), (13, 13), (13, 10)], fill=255); d.ellipse([5, 5, 9, 9], outline=255); return im
def g_power():
    im, d = _g(15); d.arc([2, 2, 12, 12], -60, 240, fill=255); d.line([(7, 1), (7, 7)], fill=255); return im
def g_battery():
    im, d = _g(15); d.rectangle([1, 4, 12, 10], outline=255); d.rectangle([3, 6, 9, 8], fill=255); d.line([(13, 6), (13, 8)], fill=255); return im
def g_logo():
    return hires_mask(15, L_orbe)
X = dict(GL); X.update(terminal=g_terminal, pie=g_pie, pencil=g_pencil, pdf=g_pdf, calc=g_calc, image=g_image,
                   box=g_box, monitor=g_monitor, shot=g_shot, power=g_power, battery=g_battery, logo=g_logo)

# nome do ícone -> glyph (nomes conferidos nos .desktop do Debian 13)
ICON_MAP = {
    "org.xfce.thunar": "folder", "system-file-manager": "folder", "thunar": "folder", "folder": "folder",
    "firefox-esr": "globe", "web-browser": "globe", "org.gnome.Calendar": "calendar", "x-office-calendar": "calendar",
    "org.gnome.Weather": "cloud", "org.gnome.Rhythmbox3": "note", "rhythmbox": "note", "multimedia-audio-player": "note",
    "org.gnome.Evince": "pdf", "evince": "pdf", "org.xfce.mousepad": "pencil", "accessories-text-editor": "pencil",
    "org.xfce.terminal": "terminal", "utilities-terminal": "terminal", "org.xfce.terminalemulator": "terminal",
    "org.gnome.baobab": "pie", "baobab": "pie", "org.gnome.DiskUtility": "box", "gnome-disks": "box",
    "multimedia-volume-control": "speaker", "org.pulseaudio.pavucontrol": "speaker", "audio-volume-high": "speaker",
    "blueman": "bt", "bluetooth": "bt", "preferences-system-bluetooth": "bt",
    "org.xfce.settings.manager": "gear", "preferences-system": "gear", "preferences-desktop": "gear",
    "org.xfce.ristretto": "image", "ristretto": "image", "org.gnome.FileRoller": "box", "file-roller": "box",
    "galculator": "calc", "accessories-calculator": "calc", "org.xfce.taskmanager": "monitor", "utilities-system-monitor": "monitor",
    "org.xfce.screenshooter": "shot", "applets-screenshooter": "shot", "system-log-out": "power", "system-shutdown": "power",
    "org.xfce.powermanager": "battery", "xfce4-power-manager-settings": "battery", "calamares": "download",
    "install-debian": "download", "system-software-install": "download", "agenteos": "logo", "agenteos-central": "gear",
    "agenteos-agente": "logo", "agenteos-voz": "mic", "agenteos-telemetria": "monitor", "nm-device-wireless": "wifi",
    "network-wireless": "wifi", "preferences-system-network": "wifi", "mail-client": "mail", "org.xfce.notification": "bell",
    "preferences-system-notifications": "bell", "org.xfce.panel.whiskermenu": "logo", "xfce4-whiskermenu": "logo",
    "start-here": "logo", "org.xfce.panel.applicationsmenu": "logo", "applications-other": "box",
}

def app_icon(gname, size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([1, 1, size - 2, size - 2], fill=CARD + (255,), outline=(60, 60, 60, 255), width=max(1, size // 64))
    gim = X[gname](); pitch = size * .58 / 15; x0 = (size - pitch * 15) / 2
    dots_from_mask(im, gim, (x0, x0), pitch, on=WHITE + (255,), ratio=.42)
    return im

def icon_theme():
    base = mk(f"{R}/usr/share/icons/AgenteOS-Dots")
    sizes = [16, 22, 24, 32, 48, 64, 128, 256]
    dirs = []
    for s in sizes:
        dd = mk(f"{base}/{s}x{s}/apps"); dirs.append(f"{s}x{s}/apps")
        for name, g in ICON_MAP.items():
            app_icon(g, s).save(f"{dd}/{name}.png")
    with open(f"{base}/index.theme", "w") as f:
        f.write("[Icon Theme]\nName=AgenteOS-Dots\nComment=Ícones monocromáticos em matriz de pontos (AGENTE/OS)\n"
                "Inherits=Adwaita,hicolor\nDirectories=" + ",".join(dirs) + "\n\n")
        for s, dname in zip(sizes, dirs):
            f.write(f"[{dname}]\nSize={s}\nContext=Applications\nType=Fixed\n\n")

# ---------------- fontes ----------------
def fonts():
    dst = mk(f"{R}/usr/share/fonts/truetype/agenteos")
    for f in os.listdir(FS): shutil.copy(os.path.join(FS, f), dst)
    shutil.copy("/workspace/distro-ia/fonte/fonts/PressStart2P-Regular.ttf", dst)
    lic = mk(f"{R}/usr/share/doc/agenteos/fontes")
    for f in ("Doto-OFL.txt", "Geist-OFL.txt"): shutil.copy(f"/workspace/distro-ia/fonte/fonts/{f}", lic)

# ---------------- wallpaper / login ----------------
def wallpaper(W=1920, H=1080, with_text=True):
    im = dotgrid(W, H, step=24, r=1.3, col=(26, 26, 26)); d = ImageDraw.Draw(im)
    # anel de pontos decorativo, canto inferior direito
    cx, cy, rr = W - 260, H - 250, 150
    for i in range(48):
        a = 2 * math.pi * i / 48; x, y = cx + rr * math.cos(a), cy + rr * math.sin(a); r = 4 if i % 4 else 6
        d.ellipse([x - r, y - r, x + r, y + r], fill=(48, 48, 48))
    d.ellipse([cx + rr * math.cos(-0.9) - 7, cy + rr * math.sin(-0.9) - 7, cx + rr * math.cos(-0.9) + 7, cy + rr * math.sin(-0.9) + 7], fill=RED)
    if with_text:
        d.text((W - 80, H - 60), "AGENTE/OS", font=font("Doto-Bold.ttf", 34), fill=(70, 70, 70), anchor="rs")
    return im

# ---------------- GRUB ----------------
def grub_theme(dst, prefix):
    mk(dst)
    im = dotgrid(1920, 1080, step=26, r=1.5, col=(30, 30, 30), bg=(0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, rr = 1500, 540, 250
    for i in range(60):
        a = 2 * math.pi * i / 60; x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(60, 60, 60) if i % 5 else (150, 150, 150))
    lg = logo_badge(L_orbe, 300, red_dot=True, bg=False); im.paste(lg, (cx - 150, cy - 150), lg)
    im.save(f"{dst}/background.png")
    # pílula de seleção: só w/c/e (sem n/s, para não somar altura fora do item)
    for f in os.listdir(dst):
        if f.startswith("select_"): os.unlink(os.path.join(dst, f))
    sel = Image.new("RGBA", (88, 44), (0, 0, 0, 0)); ImageDraw.Draw(sel).rounded_rectangle([0, 0, 87, 43], radius=21, fill=WHITE + (255,))
    sel.crop((0, 0, 22, 44)).save(f"{dst}/select_w.png"); sel.crop((22, 0, 66, 44)).save(f"{dst}/select_c.png"); sel.crop((66, 0, 88, 44)).save(f"{dst}/select_e.png")
    # fontes PF2
    names = {}
    for ttf, size, key in (("Doto-Bold.ttf", 64, "title"), ("Doto-Bold.ttf", 24, "dot"), ("GeistMono-Regular.ttf", 22, "item"),
                           ("GeistMono-Regular.ttf", 16, "small"), ("GeistMono-Bold.ttf", 22, "itembold")):
        out = f"{dst}/{key}.pf2"
        subprocess.run(["grub-mkfont", "-s", str(size), "-o", out, os.path.join(FS, ttf)], check=True)
        raw = open(out, "rb").read(); i = raw.find(b"NAME") + 8; names[key] = raw[i:raw.find(b"\0", i)].decode()
    theme = f'''# Tema GRUB AGENTE/OS - monocromático, matriz de pontos
desktop-image: "background.png"
desktop-image-scale-method: "crop"
desktop-color: "#000000"
title-text: ""
terminal-font: "{names['small']}"

+ label {{ left = 7% top = 18% width = 50% height = 80 text = "AGENTE/OS" font = "{names['title']}" color = "#F5F5F5" }}
+ label {{ left = 7% top = 18%+86 width = 50% height = 24 text = "SISTEMA OPERACIONAL AGÊNTICO  //  DEBIAN 13" font = "{names['small']}" color = "#808080" }}

+ boot_menu {{
  left = 7% top = 38% width = 46% height = 44%
  item_font = "{names['item']}" selected_item_font = "{names['itembold']}"
  item_color = "#B2B2B2" selected_item_color = "#000000"
  item_height = 44 item_padding = 0 item_spacing = 12
  icon_width = 0 icon_height = 0 item_icon_space = 0
  selected_item_pixmap_style = "select_*.png"
  scrollbar = false
}}

+ label {{ left = 7% top = 100%-70 width = 60% height = 20 font = "{names['small']}" color = "#5A5A5A"
  text = "↑ ↓ ESCOLHER    ENTER INICIAR    E EDITAR    C TERMINAL" }}
+ label {{ id = "__timeout__" left = 7% top = 100%-100 width = 60% height = 20 font = "{names['small']}" color = "#E8302A"
  text = "● INICIANDO EM %d s" }}
'''
    open(f"{dst}/theme.txt", "w").write(theme)
    return names

# ---------------- Plymouth ----------------
def plymouth():
    dst = mk(f"{R}/usr/share/plymouth/themes/agenteos")
    lg = logo_badge(L_orbe, 220, red_dot=False, bg=False); lg.save(f"{dst}/logo.png")
    t = Image.new("RGBA", (520, 80), (0, 0, 0, 0)); ImageDraw.Draw(t).text((260, 40), "AGENTE/OS", font=font("Doto-Bold.ttf", 60), fill=WHITE + (255,), anchor="mm"); t.save(f"{dst}/texto.png")
    for nm, col, r in (("dot_on", WHITE, 6), ("dot_mid", (120, 120, 120), 6), ("dot_off", (45, 45, 45), 6), ("dot_red", RED, 6), ("bullet", WHITE, 7)):
        im = Image.new("RGBA", (2 * r + 2, 2 * r + 2), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([1, 1, 2 * r, 2 * r], fill=col + (255,)); im.save(f"{dst}/{nm}.png")
    box = Image.new("RGBA", (460, 64), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle([0, 0, 459, 63], radius=31, fill=CARD + (255,), outline=(90, 90, 90, 255), width=2); box.save(f"{dst}/entrada.png")
    open(f"{dst}/agenteos.plymouth", "w").write("""[Plymouth Theme]
Name=AGENTE/OS
Description=Tela de boot monocromática em matriz de pontos
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/agenteos
ScriptFile=/usr/share/plymouth/themes/agenteos/agenteos.script
""")
    open(f"{dst}/agenteos.script", "w").write(r'''# AGENTE/OS - Plymouth (script). Preto, pontos brancos, um único ponto vermelho.
Window.SetBackgroundTopColor(0, 0, 0);
Window.SetBackgroundBottomColor(0, 0, 0);
W = Window.GetWidth(); H = Window.GetHeight();
logo_i = Image("logo.png"); logo = Sprite(logo_i);
logo.SetPosition(W / 2 - logo_i.GetWidth() / 2, H / 2 - logo_i.GetHeight() / 2 - 70, 1);
txt_i = Image("texto.png"); txt = Sprite(txt_i);
txt.SetPosition(W / 2 - txt_i.GetWidth() / 2, H / 2 + 60, 1);
on = Image("dot_on.png"); mid = Image("dot_mid.png"); off = Image("dot_off.png"); red = Image("dot_red.png");
N = 16; RR = 22; cx = W / 2; cy = H / 2 + 175;
for (i = 0; i < N; i++) {
  ang = 2 * Math.Pi * i / N - Math.Pi / 2;
  dots[i] = Sprite(off);
  dots[i].SetPosition(cx + RR * Math.Cos(ang) - 7, cy + RR * Math.Sin(ang) - 7, 2);
}
t = 0;
fun refresh_cb() {
  t++;
  head = Math.Int(t / 3) % N;
  for (i = 0; i < N; i++) {
    d = (head - i + N) % N;
    if (d == 0) dots[i].SetImage(red);
    else if (d < 4) dots[i].SetImage(on);
    else if (d < 7) dots[i].SetImage(mid);
    else dots[i].SetImage(off);
  }
}
Plymouth.SetRefreshFunction(refresh_cb);

# --- senha (disco criptografado) ---
entry_i = Image("entrada.png"); bullet_i = Image("bullet.png");
fun display_password_cb(prompt, bullets) {
  global.pw_box = Sprite(entry_i);
  global.pw_box.SetPosition(W / 2 - entry_i.GetWidth() / 2, H / 2 + 240, 10);
  pi = Image.Text(prompt, 0.7, 0.7, 0.7, 1, "Geist 14");
  global.pw_label = Sprite(pi);
  global.pw_label.SetPosition(W / 2 - pi.GetWidth() / 2, H / 2 + 212, 10);
  for (i = 0; i < 24; i++) { if (global.pw_b[i]) global.pw_b[i].SetOpacity(0); }
  for (i = 0; i < bullets && i < 24; i++) {
    global.pw_b[i] = Sprite(bullet_i);
    global.pw_b[i].SetPosition(W / 2 - 200 + i * 17, H / 2 + 265, 11);
  }
}
fun display_normal_cb() {
  if (global.pw_box) global.pw_box.SetOpacity(0);
  if (global.pw_label) global.pw_label.SetOpacity(0);
  for (i = 0; i < 24; i++) { if (global.pw_b[i]) global.pw_b[i].SetOpacity(0); }
}
Plymouth.SetDisplayPasswordFunction(display_password_cb);
Plymouth.SetDisplayNormalFunction(display_normal_cb);

fun message_cb(text) {
  mi = Image.Text(text, 0.5, 0.5, 0.5, 1, "Geist 12");
  global.msg = Sprite(mi);
  global.msg.SetPosition(W / 2 - mi.GetWidth() / 2, H - 60, 10);
}
Plymouth.SetMessageFunction(message_cb);
''')

# ---------------- xfwm4 ----------------
def xfwm4():
    dst = mk(f"{R}/usr/share/themes/AgenteOS/xfwm4"); TH = 30
    def solid(name, w, h, col):
        Image.new("RGBA", (w, h), col + (255,)).save(f"{dst}/{name}.png")
    for st, bgc, linec in (("active", (8, 8, 8), (60, 60, 60)), ("inactive", (8, 8, 8), (34, 34, 34))):
        for i in range(1, 6):
            im = Image.new("RGBA", (8, TH), bgc + (255,)); ImageDraw.Draw(im).line([(0, TH - 1), (8, TH - 1)], fill=linec + (255,))
            im.save(f"{dst}/title-{i}-{st}.png")
        for c in ("top-left", "top-right"):
            im = Image.new("RGBA", (8, TH), bgc + (255,)); dd = ImageDraw.Draw(im)
            dd.line([(0, TH - 1), (8, TH - 1)], fill=linec + (255,))
            dd.line([(0, 0), (0, TH)] if c == "top-left" else [(7, 0), (7, TH)], fill=linec + (255,))
            im.save(f"{dst}/{c}-{st}.png")
        for side, (w, h) in (("left", (1, 8)), ("right", (1, 8)), ("bottom", (8, 1)), ("bottom-left", (1, 1)), ("bottom-right", (1, 1))):
            solid(f"{side}-{st}", w, h, linec)
        for btn, g in (("close", "x"), ("hide", "_"), ("maximize", "o"), ("maximize-toggled", "O"), ("menu", "."), ("shade", "-"), ("stick", ".")):
            for state in ("", "-pressed", "-prelight"):
                im = Image.new("RGBA", (28, TH), bgc + (255,)); dd = ImageDraw.Draw(im)
                dd.line([(0, TH - 1), (28, TH - 1)], fill=linec + (255,))
                cx, cy, rr = 14, TH // 2, 7
                if btn == "close" and state:
                    dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=RED + (255,))
                elif state:
                    dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=WHITE + (255,))
                else:
                    col = (200, 200, 200) if st == "active" else (80, 80, 80)
                    dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (255,), width=2)
                    if btn == "close": dd.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=col + (255,))
                im.save(f"{dst}/{btn}-{st}{state}.png")
                if state == "-pressed": im.save(f"{dst}/{btn}-toggled-{st}{state}.png")
            Image.open(f"{dst}/{btn}-{st}.png").save(f"{dst}/{btn}-toggled-{st}.png")
    open(f"{dst}/themerc", "w").write("""# AGENTE/OS xfwm4
active_text_color=#F5F5F5
inactive_text_color=#6E6E6E
title_alignment=center
title_horizontal_offset=0
title_vertical_offset_active=0
title_vertical_offset_inactive=0
full_width_title=true
title_shadow_active=false
title_shadow_inactive=false
button_offset=6
button_spacing=2
shadow_delta_height=0
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-3
shadow_opacity=55
show_app_icon=false
""")

# ---------------- Calamares branding ----------------
def calamares():
    dst = mk(f"{R}/etc/calamares/branding/agenteos")
    logo_badge(L_orbe, 256).save(f"{dst}/logo.png")
    w = wallpaper(1200, 520, with_text=False); dd = ImageDraw.Draw(w)
    dd.text((60, 200), "AGENTE/OS", font=font("Doto-Bold.ttf", 110), fill=WHITE, anchor="lm")
    dd.text((64, 290), "o sistema que aprende com você", font=font("Geist-Regular.ttf", 30), fill=DIM, anchor="lm")
    w.save(f"{dst}/welcome.png")
    slides = [("01", "BEM-VINDO", "Um Linux monocromático, calmo e feito\npara o notebook do dia a dia."),
              ("02", "SEU AGENTE", "No primeiro login você dá um nome\nao seu agente e escolhe a logo dele."),
              ("03", "IA LOCAL", "Nenhum modelo vem embutido: você baixa\num modelo aberto e o sistema faz o ajuste fino."),
              ("04", "VOZ", "A síntese de voz (Piper) é baixada sozinha\nno primeiro início com internet."),
              ("05", "TELEMETRIA", "CPU, RAM, GPU e temperatura ficam no\nmodo avançado. Ative quando quiser.")]
    for i, (num, tit, txt) in enumerate(slides, 1):
        im = dotgrid(800, 440, step=22, r=1.2, col=(24, 24, 24)); d = ImageDraw.Draw(im)
        d.text((48, 60), num, font=font("Doto-Bold.ttf", 90), fill=(70, 70, 70), anchor="lm")
        d.text((48, 170), tit, font=font("Doto-Bold.ttf", 58), fill=WHITE, anchor="lm")
        d.multiline_text((50, 240), txt, font=font("Geist-Regular.ttf", 26), fill=(178, 178, 178), spacing=10)
        d.ellipse([740, 40, 756, 56], fill=RED if i == 1 else (60, 60, 60))
        im.save(f"{dst}/slide{i}.png")
    open(f"{dst}/branding.desc", "w").write("""---
componentName:  agenteos
welcomeStyleCalamares: true
welcomeExpandingLogo: true
windowExpanding: normal
windowSize: 1024px,680px
windowPlacement: center
sidebar: widget
navigation: widget

strings:
    productName:         "AGENTE/OS"
    shortProductName:    "AGENTE/OS"
    version:             "0.1 (Debian 13 trixie)"
    shortVersion:        "0.1"
    versionedName:       "AGENTE/OS 0.1"
    shortVersionedName:  "AGENTE/OS 0.1"
    bootloaderEntryName: "AGENTE/OS"
    productUrl:          "https://www.debian.org/"
    supportUrl:          "https://www.debian.org/support"
    knownIssuesUrl:      "https://bugs.debian.org/"
    releaseNotesUrl:     "https://www.debian.org/releases/trixie/"

images:
    productLogo:         "logo.png"
    productIcon:         "logo.png"
    productWelcome:      "welcome.png"

slideshow:               "show.qml"
slideshowAPI:            2

style:
   SidebarBackground:        "#000000"
   SidebarText:              "#F5F5F5"
   SidebarTextCurrent:       "#000000"
   SidebarBackgroundCurrent: "#F5F5F5"
""")
    qml_slides = "\n".join(f'    Slide {{ Image {{ anchors.fill: parent; source: "slide{i}.png"; fillMode: Image.PreserveAspectFit; smooth: true }} }}' for i in range(1, 6))
    open(f"{dst}/show.qml", "w").write(f"""import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {{
    id: presentation
    function nextSlide() {{ presentation.goToNextSlide(); }}
    Timer {{ id: advanceTimer; interval: 7000; running: presentation.activatedInCalamares; repeat: true; onTriggered: nextSlide() }}
    Rectangle {{ anchors.fill: parent; color: "#050505"; z: -1 }}
{qml_slides}
    function onActivate() {{ presentation.currentSlide = 0; }}
    function onLeave() {{ }}
}}
""")
    open(f"{dst}/stylesheet.qss", "w").write("""/* AGENTE/OS - Calamares: preto e branco, vermelho só como acento */
QWidget { background-color: #050505; color: #F5F5F5; font-family: "Geist"; font-size: 11pt; }
QLabel { background: transparent; }
#mainApp { background-color: #050505; }
#sidebarApp, #sidebarMenuApp { background-color: #000000; }
QPushButton { background-color: #111111; color: #F5F5F5; border: 1px solid #2A2A2A; border-radius: 16px; padding: 7px 20px; min-height: 18px; }
QPushButton:hover { border-color: #F5F5F5; }
QPushButton:pressed, QPushButton:checked { background-color: #F5F5F5; color: #000000; }
QPushButton:disabled { color: #555555; border-color: #1C1C1C; }
QPushButton#view-button-next, QPushButton#view-button-install { background-color: #F5F5F5; color: #000000; border-color: #F5F5F5; font-weight: bold; }
QPushButton#view-button-cancel:hover { border-color: #E8302A; color: #E8302A; }
QLineEdit, QComboBox, QSpinBox, QTextEdit, QPlainTextEdit { background-color: #111111; color: #F5F5F5; border: 1px solid #2A2A2A; border-radius: 12px; padding: 5px 10px; selection-background-color: #F5F5F5; selection-color: #000000; }
QLineEdit:focus, QComboBox:focus { border-color: #F5F5F5; }
QComboBox QAbstractItemView, QListView, QTreeView, QTableView { background-color: #0B0B0B; color: #F5F5F5; border: 1px solid #2A2A2A; selection-background-color: #F5F5F5; selection-color: #000000; outline: 0; }
QHeaderView::section { background-color: #111111; color: #B2B2B2; border: none; padding: 4px; }
QCheckBox::indicator, QRadioButton::indicator { width: 16px; height: 16px; border: 1px solid #808080; border-radius: 8px; background: #050505; }
QCheckBox::indicator:checked, QRadioButton::indicator:checked { background: #F5F5F5; border-color: #F5F5F5; }
QProgressBar { background-color: #111111; border: 1px solid #2A2A2A; border-radius: 8px; color: #000000; text-align: center; height: 14px; }
QProgressBar::chunk { background-color: #F5F5F5; border-radius: 7px; }
QScrollBar:vertical { background: #050505; width: 10px; }
QScrollBar::handle:vertical { background: #2A2A2A; border-radius: 5px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
QToolTip { background-color: #F5F5F5; color: #000000; border: none; }
QGroupBox { border: 1px solid #2A2A2A; border-radius: 14px; margin-top: 14px; padding-top: 10px; }
QGroupBox::title { color: #808080; subcontrol-origin: margin; left: 14px; }
""")

def logos():
    dst = mk(f"{R}/usr/share/agenteos/logos")
    for i, (key, nome, fn) in enumerate(LOGOS, 1):
        logo_badge(fn, 512).save(f"{dst}/{i}-{key}.png")
        logo_badge(fn, 128).save(f"{dst}/{i}-{key}-128.png")
        logo_badge(fn, 48).save(f"{dst}/{i}-{key}-48.png")
    open(f"{dst}/logos.txt", "w").write("".join(f"{i}-{k}\t{n}\n" for i, (k, n, _) in enumerate(LOGOS, 1)))
    # prévia para o RESUMO
    sheet = Image.new("RGB", (6 * 220 + 40, 300), BG); d = ImageDraw.Draw(sheet)
    for i, (k, n, fn) in enumerate(LOGOS):
        b = logo_badge(fn, 200); sheet.paste(b, (20 + i * 220, 20), b)
        d.text((120 + i * 220, 255), f"{i+1} · {n}", font=font("Geist-Regular.ttf", 20), fill=(178, 178, 178), anchor="mm")
    mk(os.path.join(HERE, "..", "screens")); sheet.save(os.path.join(HERE, "..", "screens", "00-logos-do-agente.png"))

if __name__ == "__main__":
    fonts(); logos(); icon_theme(); xfwm4(); plymouth(); calamares()
    bg = mk(f"{R}/usr/share/backgrounds/agenteos")
    wallpaper().save(f"{bg}/agenteos-1920x1080.png"); wallpaper(2560, 1600).save(f"{bg}/agenteos-2560x1600.png")
    dotgrid(1920, 1080, step=24, r=1.3, col=(26, 26, 26)).save(f"{bg}/agenteos-login.png")
    n1 = grub_theme(f"{G}/agenteos", "/boot/grub/agenteos")
    n2 = grub_theme(f"{R}/usr/share/grub/themes/agenteos", "/usr/share/grub/themes/agenteos")
    print("GRUB fonts:", n1)
    print("ok")

# ---------------- glyphs para o Conky (Lua) ----------------
def glyphs_lua():
    dst = mk(f"{R}/usr/share/agenteos/conky")
    names = ["wifi", "bt", "speaker", "sun", "cloud", "note", "bell", "calendar", "battery", "pie", "plug", "logo", "mic", "monitor", "download", "check"]
    out = ["-- gerado por gen_assets.py: glyphs 15x15 (1 = ponto aceso)", "GLYPHS = {"]
    for n in names:
        im = X[n](); rows = []
        for y in range(15):
            rows.append("".join("1" if im.getpixel((x, y)) > 110 else "0" for x in range(15)))
        out.append(f'  {n} = {{' + ",".join(f'"{r}"' for r in rows) + "},")
    out.append("}")
    open(f"{dst}/glyphs.lua", "w").write("\n".join(out) + "\n")

glyphs_lua()
