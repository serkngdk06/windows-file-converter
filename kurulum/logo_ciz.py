# -*- coding: utf-8 -*-
"""Programın logosunu (logo.png) çizer.  Kullanım: python logo_ciz.py ..\logo.png"""
import math, sys
from PIL import Image, ImageDraw
SARI, SIYAH = (253, 226, 0), (17, 17, 17)
K = 4; B = 1024 * K

def ciz(yol):
    im = Image.new("RGB", (B, B), SARI)
    d = ImageDraw.Draw(im)
    s = lambda v: int(round(v * K))
    # Belge
    x0, y0, x1, y1, kat = 250, 130, 774, 894, 170
    d.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], radius=s(56), fill=SIYAH)
    d.polygon([(s(x1 - kat), s(y0 - 4)), (s(x1 + 4), s(y0 - 4)), (s(x1 + 4), s(y0 + kat))], fill=SARI)   # köşeyi kes
    d.line([(s(x1 - kat), s(y0)), (s(x1 - kat), s(y0 + kat)), (s(x1), s(y0 + kat))], fill=SARI,
           width=s(24), joint="curve")                                                                        # kıvrık köşe
    # Satırlar
    for yy, uz in ((236, 230), (300, 150)):
        d.rounded_rectangle([s(340), s(yy), s(340 + uz), s(yy + 34)], radius=s(17), fill=SARI)
    # Dönüşüm okları
    cx, cy, r, w = 512, 600, 168, 62
    kutu = [s(cx - r), s(cy - r), s(cx + r), s(cy + r)]
    for bas, son in ((205, 320), (25, 140)):
        d.arc(kutu, bas, son, fill=SARI, width=s(w))
        a = math.radians(son)
        ux, uy = cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)  # yayın orta çizgisi
        tx, ty = -math.sin(a), math.cos(a)
        nx, ny = math.cos(a), math.sin(a)
        L, G = 92, 76
        d.polygon([(s(ux + nx * G), s(uy + ny * G)), (s(ux - nx * G), s(uy - ny * G)),
                   (s(ux + tx * L), s(uy + ty * L))], fill=SARI)
    im.resize((1024, 1024), Image.LANCZOS).save(yol)

ciz(sys.argv[1])
