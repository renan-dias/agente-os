"""Glyphs originais desenhados em grade pequena e renderizados como pontos (estilo matriz de pontos)."""
from PIL import Image, ImageDraw
from mono import M

def _g(n=15):
    im = Image.new("L", (n, n), 0); return im, ImageDraw.Draw(im)

def g_wifi(level=3):
    im, d = _g(15)
    for i, r in enumerate((7, 5, 3)):
        if 3 - i <= level: d.arc([7 - r, 11 - r, 7 + r, 11 + r], 225, 315, fill=255)
    d.point((7, 11), fill=255); return im
def g_bt():
    im, d = _g(15)
    d.line([(7, 1), (7, 13)], fill=255); d.line([(7, 1), (10, 4), (4, 10)], fill=255); d.line([(4, 4), (10, 10), (7, 13)], fill=255); return im
def g_headphones():
    im, d = _g(15)
    d.arc([2, 2, 12, 14], 180, 360, fill=255)
    d.rectangle([2, 8, 4, 12], fill=255); d.rectangle([10, 8, 12, 12], fill=255); return im
def g_speaker():
    im, d = _g(15)
    d.polygon([(1, 5), (4, 5), (8, 2), (8, 12), (4, 9), (1, 9)], outline=255)
    d.arc([6, 4, 11, 10], 300, 60, fill=255); d.arc([6, 1, 14, 13], 300, 60, fill=255); return im
def g_sun():
    im, d = _g(15)
    d.ellipse([4, 4, 10, 10], outline=255)
    for (a, b, c, e) in ((7, 0, 7, 1), (7, 13, 7, 14), (0, 7, 1, 7), (13, 7, 14, 7), (2, 2, 2, 2), (12, 2, 12, 2), (2, 12, 2, 12), (12, 12, 12, 12)):
        d.line([(a, b), (c, e)], fill=255)
    return im
def g_cloud():
    im, d = _g(15)
    d.ellipse([1, 6, 7, 12], outline=255); d.ellipse([4, 2, 11, 9], outline=255); d.ellipse([8, 5, 14, 12], outline=255)
    d.rectangle([4, 7, 11, 11], fill=0); d.ellipse([2, 7, 6, 11], fill=0); d.ellipse([5, 3, 10, 8], fill=0); d.ellipse([9, 6, 13, 11], fill=0)
    d.line([(4, 12), (11, 12)], fill=255); return im
def g_note():
    im, d = _g(15)
    d.ellipse([1, 9, 5, 13], fill=255); d.ellipse([8, 8, 12, 12], fill=255)
    d.line([(5, 11), (5, 2)], fill=255); d.line([(12, 10), (12, 1)], fill=255); d.line([(5, 2), (12, 1)], fill=255); d.line([(5, 3), (12, 2)], fill=255); return im
def g_bell():
    im, d = _g(15)
    d.arc([3, 2, 11, 12], 180, 360, fill=255); d.line([(3, 7), (3, 10), (1, 11), (13, 11), (11, 10), (11, 7)], fill=255)
    d.point((7, 1), fill=255); d.line([(6, 13), (8, 13)], fill=255); return im
def g_moon():
    im, d = _g(15)
    d.ellipse([1, 1, 13, 13], fill=255); d.ellipse([5, -1, 16, 10], fill=0); return im
def g_camera():
    im, d = _g(15)
    d.rectangle([1, 4, 13, 12], outline=255); d.rectangle([4, 2, 7, 4], outline=255); d.ellipse([5, 6, 9, 10], outline=255); return im
def g_mic():
    im, d = _g(15)
    d.rounded_rectangle([5, 1, 9, 8], radius=2, outline=255); d.arc([3, 3, 11, 11], 0, 180, fill=255)
    d.line([(7, 11), (7, 13)], fill=255); d.line([(5, 13), (9, 13)], fill=255); return im
def g_download():
    im, d = _g(15)
    d.line([(7, 1), (7, 9)], fill=255); d.line([(4, 6), (7, 9), (10, 6)], fill=255); d.line([(1, 10), (1, 13), (13, 13), (13, 10)], fill=255); return im
def g_mail():
    im, d = _g(15)
    d.rectangle([1, 3, 13, 11], outline=255); d.line([(1, 3), (7, 8), (13, 3)], fill=255); return im
def g_calendar():
    im, d = _g(15)
    d.rectangle([1, 3, 13, 13], outline=255); d.line([(1, 5), (13, 5)], fill=255); d.line([(4, 1), (4, 3)], fill=255); d.line([(10, 1), (10, 3)], fill=255)
    for x in (4, 7, 10):
        for y in (8, 11): d.point((x, y), fill=255)
    return im
def g_folder():
    im, d = _g(15)
    d.line([(1, 3), (5, 3), (6, 4), (13, 4), (13, 12), (1, 12), (1, 3)], fill=255); d.line([(1, 6), (13, 6)], fill=255); return im
def g_globe():
    im, d = _g(15)
    d.ellipse([1, 1, 13, 13], outline=255); d.ellipse([4, 1, 10, 13], outline=255); d.line([(1, 7), (13, 7)], fill=255); return im
def g_gear():
    im, d = _g(15)
    d.ellipse([3, 3, 11, 11], outline=255); d.ellipse([6, 6, 8, 8], outline=255)
    for p in ((7, 0), (7, 1), (7, 13), (7, 14), (0, 7), (1, 7), (13, 7), (14, 7), (2, 2), (12, 2), (2, 12), (12, 12)): d.point(p, fill=255)
    return im
def g_doc():
    im, d = _g(15)
    d.line([(3, 1), (9, 1), (12, 4), (12, 13), (3, 13), (3, 1)], fill=255); d.line([(5, 6), (10, 6)], fill=255); d.line([(5, 9), (10, 9)], fill=255); return im
def g_plug():
    im, d = _g(15)
    d.polygon([(8, 0), (3, 8), (7, 8), (6, 14), (11, 6), (7, 6)], fill=255); return im
def g_play():
    im, d = _g(15)
    d.polygon([(4, 2), (12, 7), (4, 12)], fill=255); return im
def g_pause():
    im, d = _g(15)
    d.rectangle([3, 2, 5, 12], fill=255); d.rectangle([9, 2, 11, 12], fill=255); return im
def g_next():
    im, d = _g(15)
    d.polygon([(2, 3), (8, 7), (2, 11)], fill=255); d.polygon([(7, 3), (13, 7), (7, 11)], fill=255); return im
def g_prev():
    return g_next().transpose(Image.FLIP_LEFT_RIGHT)
def g_check():
    im, d = _g(15)
    d.line([(2, 7), (5, 10), (12, 3)], fill=255); return im
def g_shield():
    im, d = _g(15)
    d.line([(7, 1), (12, 3), (12, 7), (7, 13), (2, 7), (2, 3), (7, 1)], fill=255); d.line([(5, 7), (7, 9), (10, 5)], fill=255); return im

def glyph(img, gim, xy, pitch, color=M["white"], ratio=0.4, off=None):
    d = ImageDraw.Draw(img); x0, y0 = xy; r = pitch * ratio
    w, h = gim.size
    for y in range(h):
        for x in range(w):
            cx, cy = x0 + x * pitch + pitch / 2, y0 + y * pitch + pitch / 2
            if gim.getpixel((x, y)) > 100: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
            elif off: d.ellipse([cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45], fill=off)
    return (w * pitch, h * pitch)

def glyph_c(img, gim, center, pitch, color=M["white"], ratio=0.4, off=None):
    w, h = gim.size
    return glyph(img, gim, (center[0] - w * pitch / 2, center[1] - h * pitch / 2), pitch, color, ratio, off)

ALL = dict(wifi=g_wifi, bt=g_bt, headphones=g_headphones, speaker=g_speaker, sun=g_sun, cloud=g_cloud, note=g_note, bell=g_bell,
           moon=g_moon, camera=g_camera, mic=g_mic, download=g_download, mail=g_mail, calendar=g_calendar, folder=g_folder,
           globe=g_globe, gear=g_gear, doc=g_doc, plug=g_plug, play=g_play, pause=g_pause, next=g_next, prev=g_prev, check=g_check, shield=g_shield)
