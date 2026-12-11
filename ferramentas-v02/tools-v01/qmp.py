#!/usr/bin/env python3
"""Mini cliente QMP para testar a ISO no QEMU headless.
  qmp.py SOCK shot arquivo.png | key ret | keys "texto" | click X Y [W H] | cmd '{"execute":...}'"""
import socket, json, sys, time
def conn(path):
    s = socket.socket(socket.AF_UNIX); s.connect(path); f = s.makefile("rw")
    f.readline(); f.write(json.dumps({"execute": "qmp_capabilities"}) + "\n"); f.flush(); rd(f); return s, f
def rd(f):
    while True:
        r = json.loads(f.readline())
        if "event" not in r: return r
def ex(f, cmd, **args):
    f.write(json.dumps({"execute": cmd, "arguments": args} if args else {"execute": cmd}) + "\n"); f.flush(); return rd(f)
KEYMAP = {" ": "spc", "\n": "ret", "-": "minus", ".": "dot", "/": "slash", ",": "comma", "=": "equal"}
ABNT2 = {"/": "ro", "|": "shift+less", ";": "slash", ":": "shift+slash", "*": "shift+8", "_": "shift+minus", ">": "shift+dot", "\"": "shift+grave_accent"}
import os
if os.environ.get("ABNT2"): KEYMAP.update(ABNT2)
def key(f, k):
    ks = k.split("+")
    ex(f, "send-key", keys=[{"type": "qcode", "data": x} for x in ks]); time.sleep(0.08)
def keys(f, txt):
    for ch in txt:
        if ch.isupper(): key(f, "shift+" + ch.lower())
        elif ch in KEYMAP: key(f, KEYMAP[ch])
        else: key(f, ch)
def click(f, x, y, W=1280, H=800, btn="left", double=False):
    X = int(x * 32767 / W); Y = int(y * 32767 / H)
    ex(f, "input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": X}}, {"type": "abs", "data": {"axis": "y", "value": Y}}])
    time.sleep(0.15)
    for _ in range(2 if double else 1):
        ex(f, "input-send-event", events=[{"type": "btn", "data": {"down": True, "button": btn}}]); time.sleep(0.08)
        ex(f, "input-send-event", events=[{"type": "btn", "data": {"down": False, "button": btn}}]); time.sleep(0.12)
if __name__ == "__main__":
    s, f = conn(sys.argv[1]); op = sys.argv[2]; a = sys.argv[3:]
    if op == "shot": print(ex(f, "screendump", filename=a[0], format="png"))
    elif op == "key":
        for k in a: key(f, k)
    elif op == "keys": keys(f, a[0])
    elif op == "click": click(f, int(a[0]), int(a[1]), *(int(v) for v in a[2:4]), **({"double": True} if "dbl" in a else {}))
    elif op == "move":
        ex(f, "input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": int(int(a[0])*32767/1280)}}, {"type": "abs", "data": {"axis": "y", "value": int(int(a[1])*32767/800)}}])
    elif op == "shake":   # chacoalhar: vai e volta rápido na horizontal (detector do AGENTE/OS)
        x0, y0 = int(a[0]), int(a[1])
        for i in range(14):
            x = x0 + (120 if i % 2 else -120)
            ex(f, "input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": int(x*32767/1280)}}, {"type": "abs", "data": {"axis": "y", "value": int(y0*32767/800)}}])
            time.sleep(0.045)
    elif op == "drag":   # drag X1 Y1 X2 Y2 (botão esquerdo)
        x1, y1, x2, y2 = (int(v) for v in a[:4]); mv = lambda x, y: ex(f, "input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": int(x*32767/1280)}}, {"type": "abs", "data": {"axis": "y", "value": int(y*32767/800)}}])
        mv(x1, y1); time.sleep(0.2); ex(f, "input-send-event", events=[{"type": "btn", "data": {"down": True, "button": "left"}}]); time.sleep(0.2)
        for i in range(1, 21): mv(x1 + (x2-x1)*i//20, y1 + (y2-y1)*i//20); time.sleep(0.03)
        time.sleep(0.2); ex(f, "input-send-event", events=[{"type": "btn", "data": {"down": False, "button": "left"}}])
    elif op == "cmd": j = json.loads(a[0]); print(ex(f, j["execute"], **j.get("arguments", {})))
