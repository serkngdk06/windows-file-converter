# -*- coding: utf-8 -*-
"""Ctrl+Alt+D ile açılan, yuvarlak ve temalı işlem seçim ekranı.

Her tema bir daire olarak çizilir (Pillow ile, kenarları yumuşatılmış). Kendi resminizi
eklemek için 'temalar' klasörüne <tema>.jpg / .png koyun (ör. ajan.jpg, blok.png).
"""
import math
import random
import ctypes
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageTk

UYG = Path(__file__).resolve().parent
import sys  # noqa: E402
sys.path.insert(0, str(UYG))
import dil as _dil  # noqa: E402
DIL = "tr"  # kisayol.pyw ayarlardan günceller
MOTOR = UYG.parent
FONTLAR = Path(r"C:\Windows\Fonts")
ANAHTAR = (255, 0, 254)  # pencerenin saydam yapılan rengi
ANAHTAR_HEX = "#ff00fe"
TABAN = 540              # tasarım boyutu (piksel, %100 ölçekte)
R_DIS, R_IC = 250, 88    # dış ve iç yarıçap (TABAN'a göre)

ORTAK = dict(golge=None, yazi_golge=None, susle=None, son_susle=None, baslik_ayrik=None,
             merkez_cizgi=None, buyuk=False, no_bicim="{}", resim_alfa=(150, 205), dilim2=None, ag=False)

TANIMLAR = {
    "taktik": dict(ad="Taktik", zemin="#0d1013", dilim="#1c242b", aktif="#2f3d26", ayrac="#0d1013",
                   ayrac_k=6, cerceve="#f0a830", cerceve_k=4, yazi="#dfe4e8", aktif_yazi="#ffffff",
                   no="#f0a830", aktif_no="#f0a830", merkez="#080a0c", merkez_cizgi="#f0a830",
                   baslik="DÖNÜŞÜM", baslik_renk="#f0a830", alt="$ {n} DOSYA", alt_renk="#9ccc54",
                   f_etiket=("bahnschrift.ttf", 18, b"SemiBold Condensed"),
                   f_no=("bahnschrift.ttf", 19, b"Bold"),
                   f_baslik=("bahnschrift.ttf", 30, b"Bold Condensed"),
                   f_alt=("bahnschrift.ttf", 17, b"SemiBold"), buyuk=True, susle="tarama"),
    "ajan": dict(ad="Ajan", zemin="#101b26", dilim="#1a2733", aktif="#ff5864", ayrac="#101b26",
                 ayrac_k=5, cerceve="#ece8e1", cerceve_k=2, yazi="#ece8e1", aktif_yazi="#101b26",
                 no="#ff5864", aktif_no="#101b26", merkez="#0b131b", merkez_cizgi="#2a3a48",
                 baslik="PROTOKOL", baslik_renk="#ece8e1", alt="{n} dosya seçildi", alt_renk="#ff5864",
                 f_etiket=("bahnschrift.ttf", 19, b"SemiBold Condensed"),
                 f_no=("bahnschrift.ttf", 17, b"SemiBold"),
                 f_baslik=("bahnschrift.ttf", 32, b"Bold Condensed"),
                 f_alt=("bahnschrift.ttf", 15, b"SemiBold"), buyuk=True, susle="cizgili",
                 son_susle="ajan"),
    "blok": dict(ad="Blok", zemin="#4a3320", dilim="#0000005a", aktif="#7b83c9c8", ayrac="#000000",
                 ayrac_k=4, cerceve="#000000", cerceve_k=5, yazi="#f0f0f0", aktif_yazi="#ffffa0",
                 no="#ffff55", aktif_no="#ffffff", merkez="#7a7a7a", merkez_cizgi="#000000",
                 baslik="MASA", baslik_renk="#ffffff", alt="{n} dosya hazır!", alt_renk="#ffff55",
                 f_etiket=("consolab.ttf", 17, None), f_no=("consolab.ttf", 17, None),
                 f_baslik=("consolab.ttf", 30, None), f_alt=("consolab.ttf", 15, None),
                 yazi_golge="#2a2a2a", no_bicim="[{}]", susle="blok"),
    "arcade": dict(ad="Arcade", zemin="#0f0415", dilim="#190d20", aktif="#f85200", ayrac="#f2ecf5",
                   ayrac_k=3, cerceve="#f2ecf5", cerceve_k=5, yazi="#f2ecf5", aktif_yazi="#0f0415",
                   no="#d5e51b", aktif_no="#0f0415", merkez="#0f0415", merkez_cizgi="#f2ecf5",
                   baslik="DÖNÜŞTÜR!", baslik_renk="#f2ecf5", alt="KREDİ {n:02d}", alt_renk="#d5e51b",
                   f_etiket=("seguibl.ttf", 16, None), f_no=("consolab.ttf", 19, None),
                   f_baslik=("impact.ttf", 34, None), f_alt=("consolab.ttf", 17, None),
                   buyuk=True, susle="tarama_crt", baslik_ayrik=("#f92434", "#00d1da")),
    "efsane": dict(ad="Efsane", zemin="#010a13", dilim="#091428", aktif="#0a323c", ayrac="#785a28",
                   ayrac_k=2, cerceve="#c8aa6e", cerceve_k=3, yazi="#cdbe91", aktif_yazi="#f0e6d2",
                   no="#0ac8b9", aktif_no="#0ac8b9", merkez="#010a13", merkez_cizgi="#c8aa6e",
                   baslik="ARENA", baslik_renk="#c8aa6e", alt="{n} dosya", alt_renk="#0ac8b9",
                   f_etiket=("georgiab.ttf", 15, None), f_no=("georgia.ttf", 16, None),
                   f_baslik=("georgiab.ttf", 28, None), f_alt=("georgia.ttf", 15, None),
                   buyuk=True, susle="halkali", son_susle="efsane"),
    "radyal": dict(ad="Radyal", zemin="#0e1014", dilim="#1d2128", aktif="#3b7cff", ayrac="#0e1014",
                   ayrac_k=6, cerceve="#0e1014", cerceve_k=8, yazi="#ffffff", aktif_yazi="#ffffff",
                   no="#7f8ba0", aktif_no="#dbe6ff", merkez="#111318", merkez_cizgi="#0e1014",
                   baslik="Dönüştür", baslik_renk="#ffffff", alt="{n} dosya", alt_renk="#7f8ba0",
                   f_etiket=("seguisb.ttf", 17, None), f_no=("seguisb.ttf", 15, None),
                   f_baslik=("seguisb.ttf", 24, None), f_alt=("segoeui.ttf", 14, None)),
    # --- dizi havasında temalar (özgün çizimler; dizilerin görselleri kullanılmaz)
    "lab": dict(ad="Laboratuvar", zemin="#0d1a11", dilim="#13261a", aktif="#8fbf3a", ayrac="#0d1a11",
                ayrac_k=5, cerceve="#2f6b3a", cerceve_k=5, yazi="#e8eadc", aktif_yazi="#0d1a11",
                no="#c9d94a", aktif_no="#0d1a11", merkez="#0a140d", merkez_cizgi="#8fbf3a",
                baslik="Dönüştür", baslik_renk="#e8eadc", alt="{n} dosya", alt_renk="#c9d94a",
                f_etiket=("bahnschrift.ttf", 17, b"SemiBold"), f_no=("bahnschrift.ttf", 16, b"Bold"),
                f_baslik=("georgiab.ttf", 22, None), f_alt=("bahnschrift.ttf", 15, b"Regular"),
                susle="altigen"),
    "soygun": dict(ad="Soygun", zemin="#0d0d0d", dilim="#1a1a1a", aktif="#c1121f", ayrac="#0d0d0d",
                   ayrac_k=5, cerceve="#c1121f", cerceve_k=5, yazi="#f2f2f2", aktif_yazi="#ffffff",
                   no="#c1121f", aktif_no="#ffffff", merkez="#0d0d0d", merkez_cizgi="#c1121f",
                   baslik="PLAN", baslik_renk="#f2f2f2", alt="{n} dosya", alt_renk="#ff5a64",
                   f_etiket=("courbd.ttf", 16, None), f_no=("courbd.ttf", 18, None),
                   f_baslik=("courbd.ttf", 26, None), f_alt=("courbd.ttf", 15, None),
                   buyuk=True, no_bicim="{:02d}", susle="banknot"),
    "vadi": dict(ad="Vadi", zemin="#121417", dilim="#1c2026", aktif="#8a1c1c", ayrac="#121417",
                 ayrac_k=6, cerceve="#9aa3ad", cerceve_k=3, yazi="#d9dde3", aktif_yazi="#ffffff",
                 no="#9aa3ad", aktif_no="#ffffff", merkez="#0c0e10", merkez_cizgi="#8a1c1c",
                 baslik="VADİ", baslik_renk="#d9dde3", alt="{n} dosya", alt_renk="#b33a3a",
                 f_etiket=("bahnschrift.ttf", 18, b"Bold Condensed"), f_no=("bahnschrift.ttf", 17, b"Bold"),
                 f_baslik=("bahnschrift.ttf", 30, b"Bold Condensed"), f_alt=("bahnschrift.ttf", 15, b"SemiBold"),
                 buyuk=True, susle="tarama"),
    "hamle": dict(ad="Hamle", zemin="#14090b", dilim="#1f0f12", aktif="#5a0f1a", ayrac="#c9a45c",
                  ayrac_k=1.5, cerceve="#c9a45c", cerceve_k=3, yazi="#e9dcc6", aktif_yazi="#f5e6c8",
                  no="#c9a45c", aktif_no="#f5e6c8", merkez="#14090b", merkez_cizgi="#c9a45c",
                  baslik="Hamle", baslik_renk="#e9dcc6", alt="{n} dosya", alt_renk="#c9a45c",
                  f_etiket=("georgia.ttf", 17, None), f_no=("georgiab.ttf", 16, None),
                  f_baslik=("georgiab.ttf", 24, None), f_alt=("georgiai.ttf", 15, None),
                  son_susle="efsane"),
    # --- çizgi film / süper kahraman havasında temalar (özgün çizimler)
    "kure": dict(ad="Küre", zemin="#0b1020", dilim="#141b33", aktif="#ff7a1a", ayrac="#0b1020",
                 ayrac_k=5, cerceve="#36d6e7", cerceve_k=4, yazi="#e8f0ff", aktif_yazi="#0b1020",
                 no="#36d6e7", aktif_no="#0b1020", merkez="#0b1020", merkez_cizgi="#ff7a1a",
                 baslik="SAVAŞ!", baslik_renk="#ffffff", alt="{n} dosya", alt_renk="#36d6e7",
                 f_etiket=("seguibl.ttf", 15, None), f_no=("seguibl.ttf", 17, None),
                 f_baslik=("seguibl.ttf", 24, None), f_alt=("seguisb.ttf", 15, None),
                 buyuk=True, susle="enerji", baslik_ayrik=(None, "#ff7a1a")),
    "orumcek": dict(ad="Örümcek", zemin="#0f1b3d", dilim="#c0161f", dilim2="#14306b", aktif="#ffffff",
                    ayrac="#0a0a0a", ayrac_k=3, cerceve="#0a0a0a", cerceve_k=5, yazi="#ffffff",
                    aktif_yazi="#c0161f", no="#ffd5d5", aktif_no="#14306b", merkez="#c0161f",
                    merkez_cizgi="#0a0a0a", baslik="AĞ AT!", baslik_renk="#ffffff", alt="{n} dosya",
                    alt_renk="#ffd5d5", f_etiket=("seguibl.ttf", 15, None), f_no=("seguibl.ttf", 16, None),
                    f_baslik=("impact.ttf", 28, None), f_alt=("seguisb.ttf", 14, None),
                    buyuk=True, ag=True),
    "kahraman": dict(ad="Kahraman", zemin="#ffd60a", dilim="#ffffffc8", dilim2="#ffd60a00", aktif="#e62429",
                     ayrac="#111111", ayrac_k=5, cerceve="#111111", cerceve_k=7, yazi="#111111",
                     aktif_yazi="#ffffff", no="#e62429", aktif_no="#ffd60a", merkez="#e62429",
                     merkez_cizgi="#111111", baslik="BAM!", baslik_renk="#ffffff", alt="{n} DOSYA",
                     alt_renk="#ffd60a", f_etiket=("impact.ttf", 18, None), f_no=("impact.ttf", 19, None),
                     f_baslik=("impact.ttf", 32, None), f_alt=("impact.ttf", 16, None),
                     buyuk=True, susle="benek", baslik_ayrik=("#111111", None), golge="#111111"),
    "gece": dict(ad="Gece", zemin="#15161e", dilim="#1f2130", aktif="#30335a", ayrac="#15161e",
                 ayrac_k=5, cerceve="#a58bff", cerceve_k=2, yazi="#e8e8f2", aktif_yazi="#ffffff",
                 no="#8a8fb0", aktif_no="#a58bff", merkez="#15161e", merkez_cizgi="#30335a",
                 baslik="Ne yapalım?", baslik_renk="#e8e8f2", alt="{n} dosya", alt_renk="#a58bff",
                 f_etiket=("segoeui.ttf", 17, None), f_no=("segoeui.ttf", 14, None),
                 f_baslik=("seguisb.ttf", 23, None), f_alt=("segoeui.ttf", 14, None)),
    "sade": dict(ad="Sade", zemin="#f3f3f3", dilim="#ffffff", aktif="#dcebfa", ayrac="#e3e3e3",
                 ayrac_k=3, cerceve="#c9c9c9", cerceve_k=2, yazi="#1b1b1b", aktif_yazi="#0067c0",
                 no="#8a8a8a", aktif_no="#0067c0", merkez="#f3f3f3", merkez_cizgi="#d6d6d6",
                 baslik="Dönüştür", baslik_renk="#1b1b1b", alt="{n} dosya", alt_renk="#6b6b6b",
                 f_etiket=("segoeui.ttf", 17, None), f_no=("segoeui.ttf", 14, None),
                 f_baslik=("seguisb.ttf", 24, None), f_alt=("segoeui.ttf", 14, None)),
    "retro": dict(ad="Retro", zemin="#020802", dilim="#020802", aktif="#0b3d12", ayrac="#1f9a40",
                  ayrac_k=2, cerceve="#3dff6e", cerceve_k=2, yazi="#3dff6e", aktif_yazi="#b6ffc8",
                  no="#1f9a40", aktif_no="#3dff6e", merkez="#020802", merkez_cizgi="#1f9a40",
                  baslik="C:\\>_", baslik_renk="#3dff6e", alt="{n} DOSYA", alt_renk="#1f9a40",
                  f_etiket=("consola.ttf", 17, None), f_no=("consola.ttf", 15, None),
                  f_baslik=("consolab.ttf", 28, None), f_alt=("consola.ttf", 14, None),
                  buyuk=True, susle="tarama_crt_yesil"),
}
for _t in TANIMLAR.values():
    for _k, _v in ORTAK.items():
        _t.setdefault(_k, _v)

TEMALAR = list(TANIMLAR)
TEMA_ADI = {k: v["ad"] for k, v in TANIMLAR.items()}


# ------------------------------------------------------------------ yardımcılar
def renk(h, alfa=None):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = int(h[6:8], 16) if len(h) == 8 else 255
    return (r, g, b, a if alfa is None else alfa)


_fontlar = {}


def font(tanim, olcek):
    ad, boyut, varyant = tanim
    anahtar = (ad, boyut, varyant, round(olcek, 3))
    if anahtar not in _fontlar:
        try:
            f = ImageFont.truetype(str(FONTLAR / ad), max(8, round(boyut * olcek)))
            if varyant:
                f.set_variation_by_name(varyant)
        except Exception:
            f = ImageFont.truetype(str(FONTLAR / "segoeui.ttf"), max(8, round(boyut * olcek)))
        _fontlar[anahtar] = f
    return _fontlar[anahtar]


def iki_satir(d, yazi, f, en_fazla):
    if d.textlength(yazi, font=f) <= en_fazla or " " not in yazi:
        return yazi
    kelimeler = yazi.split(" ")
    en_iyi, fark = yazi, 10 ** 9
    for i in range(1, len(kelimeler)):
        a, b = " ".join(kelimeler[:i]), " ".join(kelimeler[i:])
        uz = max(d.textlength(a, font=f), d.textlength(b, font=f))
        if uz < fark:
            en_iyi, fark = a + "\n" + b, uz
    return en_iyi


def tema_resmi(tema):
    """Kullanıcının koyduğu tema resmi: <motor>/temalar veya kurulum klasörü/temalar."""
    yerler = [MOTOR / "temalar"]
    try:
        yerler.insert(0, Path((MOTOR / "kaynak.txt").read_text(encoding="utf-8-sig").strip()) / "temalar")
    except Exception:
        pass
    for y in yerler:
        for uz in (".jpg", ".jpeg", ".png", ".webp"):
            p = y / f"{tema}{uz}"
            if p.is_file():
                try:
                    return Image.open(p).convert("RGB")
                except Exception:
                    pass
    return None


# ------------------------------------------------------------------ süslemeler (dairenin içi)
def _susle(ad, d, S, k, rnd):
    if ad == "tarama":
        for x in range(-S, S, int(16 * k)):
            d.line([(x, 0), (x + S, S)], fill=renk("#12181d"), width=max(1, int(2 * k)))
    elif ad == "cizgili":
        for x in range(-S, S, int(30 * k)):
            d.line([(x, 0), (x + S, S)], fill=renk("#152230"), width=int(6 * k))
    elif ad in ("tarama_crt", "tarama_crt_yesil"):
        r = renk("#16091d") if ad == "tarama_crt" else renk("#061206")
        for y in range(0, S, int(4 * k)):
            d.line([(0, y), (S, y)], fill=r, width=max(1, int(1.5 * k)))
    elif ad == "grenli":
        for _ in range(2500):
            x, y = rnd.randrange(S), rnd.randrange(S)
            t = max(1, int(k))
            d.rectangle([x, y, x + t, y + t], fill=renk("#e6dfcf"))
    elif ad == "halkali":
        c = S / 2
        for rr in range(int(R_IC * k), int(R_DIS * k), int(18 * k)):
            d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=renk("#06111f"), width=max(1, int(k)))
    elif ad == "altigen":  # kimya: altıgen halkalar
        b = 26 * k
        for sira, y in enumerate(range(0, S + int(b), int(b * 1.5))):
            for x in range(0, S + int(b * 2), int(b * 1.74)):
                xx = x + (b * 0.87 if sira % 2 else 0)
                nk = [(xx + b * 0.8 * math.cos(math.radians(60 * j + 30)),
                       y + b * 0.8 * math.sin(math.radians(60 * j + 30))) for j in range(6)]
                d.polygon(nk, outline=renk("#16301f"), width=max(1, int(1.5 * k)))
    elif ad == "enerji":  # merkezden yayılan ışınlar
        c = S / 2
        for derece in range(0, 360, 8):
            a = math.radians(derece)
            d.line([(c, c), (c + S * math.cos(a), c + S * math.sin(a))], fill=renk("#121a33"),
                   width=max(1, int(3 * k)))
    elif ad == "benek":  # çizgi roman yarım ton noktaları
        b = 12 * k
        for sira, y in enumerate(range(0, S, int(b))):
            for x in range(0, S, int(b)):
                xx = x + (b / 2 if sira % 2 else 0)
                d.ellipse([xx - 2.6 * k, y - 2.6 * k, xx + 2.6 * k, y + 2.6 * k], fill=renk("#f0a400"))
    elif ad == "banknot":  # ince para deseni
        for x in range(-S, S, int(10 * k)):
            d.line([(x, 0), (x + S, S)], fill=renk("#141414"), width=max(1, int(k)))
            d.line([(x + S, 0), (x, S)], fill=renk("#121212"), width=max(1, int(k)))
    elif ad == "izgara":
        for i, v in enumerate(range(0, S, int(16 * k))):
            r = renk("#2a5a8e") if i % 5 == 0 else renk("#174679")
            d.line([(v, 0), (v, S)], fill=r, width=max(1, int(k)))
            d.line([(0, v), (S, v)], fill=r, width=max(1, int(k)))
    elif ad == "blok":
        B = int(20 * k)
        c = S / 2
        cim = ["#4f8a31", "#5d9b3a", "#467c2b", "#62a33d"]
        toprak = ["#4a3320", "#553b25", "#43301d", "#5b4029", "#3d2b1a"]
        tas = ["#6e6e6e", "#7b7b7b", "#616161", "#868686"]
        for y in range(0, S, B):
            for x in range(0, S, B):
                u = math.hypot(x + B / 2 - c, y + B / 2 - c) / k
                if u > R_DIS - 26:
                    secenek = cim
                elif u > R_DIS - 44:
                    secenek = cim + toprak
                elif u < R_IC + 6:
                    secenek = tas
                else:
                    secenek = tas if rnd.random() < 0.05 else toprak
                d.rectangle([x, y, x + B, y + B], fill=renk(rnd.choice(secenek)))


def _son_susle(ad, d, c, k, t):
    if ad == "ajan":
        R = (R_DIS + 9) * k
        d.arc([c - R, c - R, c + R, c + R], -70, -25, fill=renk("#ff5864"), width=int(7 * k))
        d.arc([c - R, c - R, c + R, c + R], 110, 155, fill=renk("#ff5864"), width=int(7 * k))
    elif ad == "cetvel":
        for derece in range(0, 360, 10):
            a = math.radians(derece)
            uzun = derece % 30 == 0
            r1, r2 = (R_DIS + 4) * k, (R_DIS + (16 if uzun else 10)) * k
            d.line([(c + r1 * math.cos(a), c + r1 * math.sin(a)), (c + r2 * math.cos(a), c + r2 * math.sin(a))],
                   fill=renk("#eef6fd"), width=max(1, int(1.5 * k)))
    elif ad == "efsane":
        altin, koyu = renk(t["cerceve"]), renk(t["ayrac"])
        R = (R_DIS + 9) * k
        d.ellipse([c - R, c - R, c + R, c + R], outline=koyu, width=max(1, int(1.5 * k)))
        ri = (R_IC - 7) * k
        d.ellipse([c - ri, c - ri, c + ri, c + ri], outline=koyu, width=max(1, int(1.5 * k)))
        for derece in (0, 90, 180, 270):
            a = math.radians(derece)
            x, y, b = c + R * math.cos(a), c + R * math.sin(a), 9 * k
            d.polygon([(x, y - b), (x + b, y), (x, y + b), (x - b, y)], fill=renk(t["zemin"]), outline=altin,
                      width=max(1, int(2 * k)))
    elif ad == "riso":
        R = R_DIS * k
        o = 5 * k
        d.ellipse([c - R + o, c - R + o * 0.6, c + R + o, c + R + o * 0.6], outline=renk("#fe419d"),
                  width=int(3 * k))


# ------------------------------------------------------------------ amblemler (özgün çizimler)
def _amblem_nisangah(d, x, y, h, k):
    amber, w = renk("#f0a830"), max(1, int(3 * k))
    d.ellipse([x - h * 0.72, y - h * 0.72, x + h * 0.72, y + h * 0.72], outline=amber, width=w)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        d.line([(x + dx * h, y + dy * h), (x + dx * h * 0.32, y + dy * h * 0.32)], fill=amber, width=w)
    d.ellipse([x - 3 * k, y - 3 * k, x + 3 * k, y + 3 * k], fill=renk("#9ccc54"))


def _amblem_ajan(d, x, y, h, k):
    d.polygon([(x - h, y - h * 0.8), (x - h * 0.42, y - h * 0.8), (x + h * 0.15, y + h * 0.85),
               (x - h * 0.42, y + h * 0.85)], fill=renk("#ff5864"))
    d.polygon([(x + h * 0.42, y - h * 0.8), (x + h, y - h * 0.8), (x + h * 0.62, y + h * 0.25),
               (x + h * 0.05, y + h * 0.25)], fill=renk("#ece8e1"))


def _amblem_kup(d, x, y, h, k):
    w = max(1, int(2 * k))
    ust = [(x, y - h), (x + h, y - h / 2), (x, y), (x - h, y - h / 2)]
    sol = [(x - h, y - h / 2), (x, y), (x, y + h), (x - h, y + h / 2)]
    sag = [(x, y), (x + h, y - h / 2), (x + h, y + h / 2), (x, y + h)]
    d.polygon(sol, fill=renk("#7a5534"))
    d.polygon(sag, fill=renk("#5b4029"))
    s = h * 0.28  # yanlardaki çim şeridi
    d.polygon([(x - h, y - h / 2), (x, y), (x, y + s), (x - h, y - h / 2 + s)], fill=renk("#4f8a31"))
    d.polygon([(x, y), (x + h, y - h / 2), (x + h, y - h / 2 + s), (x, y + s)], fill=renk("#467c2b"))
    d.polygon(ust, fill=renk("#62a33d"))
    for p in (ust, sol, sag):
        d.polygon(p, outline=renk("#000000"), width=w)


def _amblem_kol(d, x, y, h, k):
    murekkep, w = renk("#f2ecf5"), max(1, int(2.5 * k))
    d.line([(x - h * 0.2, y + h * 0.3), (x + h * 0.05, y - h * 0.5)], fill=murekkep, width=int(5 * k))
    d.rounded_rectangle([x - h, y + h * 0.25, x + h, y + h * 0.95], radius=h * 0.25,
                        fill=renk("#f85200"), outline=murekkep, width=w)
    b = h * 0.3
    d.ellipse([x + h * 0.05 - b, y - h * 0.5 - b, x + h * 0.05 + b, y - h * 0.5 + b],
              fill=renk("#d5e51b"), outline=murekkep, width=w)
    for bx in (0.45, 0.75):
        d.ellipse([x + h * bx - 4 * k, y + h * 0.6 - 4 * k, x + h * bx + 4 * k, y + h * 0.6 + 4 * k],
                  fill=renk("#d5e51b"))


def _amblem_kalkan(d, x, y, h, k):
    altin, w = renk("#c8aa6e"), max(1, int(2.5 * k))
    d.polygon([(x - h * 0.75, y - h * 0.8), (x + h * 0.75, y - h * 0.8), (x + h * 0.75, y + h * 0.1),
               (x, y + h), (x - h * 0.75, y + h * 0.1)], fill=renk("#0a323c"), outline=altin, width=w)
    d.line([(x, y - h * 1.1), (x, y + h * 0.7)], fill=altin, width=int(3.5 * k))
    d.line([(x - h * 0.45, y - h * 0.45), (x + h * 0.45, y - h * 0.45)], fill=altin, width=int(3.5 * k))
    b = 5 * k
    d.polygon([(x, y - h * 1.1 - b), (x + b, y - h * 1.1), (x, y - h * 1.1 + b), (x - b, y - h * 1.1)],
              fill=renk("#0ac8b9"))


def _amblem_element(d, x, y, h, k):
    """Periyodik tablo kutusu: 'Dö' (Dönüştür)."""
    d.rounded_rectangle([x - h * 0.85, y - h * 0.95, x + h * 0.85, y + h * 0.95], radius=4 * k,
                        fill=renk("#1f5a2c"), outline=renk("#8fbf3a"), width=max(1, int(2.5 * k)))
    d.text((x - h * 0.62, y - h * 0.72), "35", font=font(("bahnschrift.ttf", 9, b"SemiBold"), k),
           fill=renk("#e8eadc"), anchor="lm")
    d.text((x, y + h * 0.08), "Dö", font=font(("georgiab.ttf", 22, None), k), fill=renk("#ffffff"), anchor="mm")


def _amblem_kasa(d, x, y, h, k):
    kirmizi, beyaz, w = renk("#c1121f"), renk("#f2f2f2"), max(1, int(2.5 * k))
    d.ellipse([x - h, y - h, x + h, y + h], outline=kirmizi, width=int(3 * k))
    for derece in range(0, 360, 30):
        a = math.radians(derece)
        d.line([(x + h * 0.78 * math.cos(a), y + h * 0.78 * math.sin(a)),
                (x + h * 0.92 * math.cos(a), y + h * 0.92 * math.sin(a))], fill=beyaz, width=w)
    for derece in (90, 210, 330):
        a = math.radians(derece)
        d.line([(x, y), (x + h * 0.6 * math.cos(a), y + h * 0.6 * math.sin(a))], fill=beyaz, width=int(3.5 * k))
    d.ellipse([x - 5 * k, y - 5 * k, x + 5 * k, y + 5 * k], fill=kirmizi)


def _amblem_kurt(d, x, y, h, k):
    nk = [(-0.78, -0.95), (-0.42, -0.4), (0.42, -0.4), (0.78, -0.95), (0.88, -0.05), (0.55, 0.38),
          (0.22, 0.62), (0, 0.98), (-0.22, 0.62), (-0.55, 0.38), (-0.88, -0.05)]
    d.polygon([(x + px * h, y + py * h) for px, py in nk], fill=renk("#9aa3ad"), outline=renk("#d9dde3"),
              width=max(1, int(1.5 * k)))
    for s in (-1, 1):
        d.polygon([(x + s * 0.18 * h, y - 0.02 * h), (x + s * 0.5 * h, y - 0.12 * h),
                   (x + s * 0.4 * h, y + 0.1 * h)], fill=renk("#8a1c1c"))
    d.polygon([(x - 0.12 * h, y + 0.62 * h), (x + 0.12 * h, y + 0.62 * h), (x, y + 0.8 * h)],
              fill=renk("#121417"))


def _amblem_maca(d, x, y, h, k):
    w, hh = h * 0.72, h
    d.rounded_rectangle([x - w, y - hh, x + w, y + hh], radius=5 * k, fill=renk("#f5e6c8"),
                        outline=renk("#c9a45c"), width=max(1, int(2 * k)))
    koyu, b = renk("#14090b"), h * 0.3
    d.ellipse([x - b * 1.55, y - b * 0.35, x - b * 0.05, y + b * 1.05], fill=koyu)
    d.ellipse([x + b * 0.05, y - b * 0.35, x + b * 1.55, y + b * 1.05], fill=koyu)
    d.polygon([(x, y - b * 1.9), (x + b * 1.5, y + b * 0.35), (x - b * 1.5, y + b * 0.35)], fill=koyu)
    d.polygon([(x, y + b * 0.4), (x + b * 0.55, y + b * 1.9), (x - b * 0.55, y + b * 1.9)], fill=koyu)
    d.text((x - w * 0.62, y - hh * 0.72), "A", font=font(("georgiab.ttf", 10, None), k), fill=renk("#5a0f1a"),
           anchor="mm")


def _amblem_kure(d, x, y, h, k):
    """Üç kabuklu, kapalı savaş küresi (özgün çizim)."""
    R = h * 0.92
    d.ellipse([x - R * 1.25, y - R * 1.25, x + R * 1.25, y + R * 1.25], outline=renk("#36d6e7"),
              width=max(1, int(2 * k)))
    d.ellipse([x - R, y - R, x + R, y + R], fill=renk("#ff7a1a"), outline=renk("#1a1206"),
              width=max(1, int(2.5 * k)))
    for derece in (-90, 30, 150):  # kabuk ayrımları: merkezden kenara kıvrık çizgiler
        a = math.radians(derece)
        b = math.radians(derece + 40)
        d.line([(x, y), (x + R * 0.55 * math.cos(b), y + R * 0.55 * math.sin(b)),
                (x + R * math.cos(a), y + R * math.sin(a))], fill=renk("#1a1206"), width=int(3 * k),
               joint="curve")
    b = R * 0.28
    d.polygon([(x, y - b), (x + b, y + b * 0.7), (x - b, y + b * 0.7)], fill=renk("#36d6e7"),
              outline=renk("#1a1206"), width=max(1, int(1.5 * k)))


def _amblem_orumcek(d, x, y, h, k):
    siyah, w = renk("#0a0a0a"), max(1, int(3 * k))
    for s in (-1, 1):
        for dy, uc in ((-0.25, (-0.95, -0.95)), (-0.05, (-1.0, -0.3)), (0.12, (-1.0, 0.35)), (0.3, (-0.85, 0.95))):
            orta = (x + s * h * 0.45, y + (dy - 0.05) * h)
            d.line([(x, y + dy * h), orta, (x + s * -uc[0] * h, y + uc[1] * h)], fill=siyah, width=w,
                   joint="curve")
    d.ellipse([x - h * 0.22, y - h * 0.55, x + h * 0.22, y - h * 0.12], fill=siyah)
    d.ellipse([x - h * 0.3, y - h * 0.2, x + h * 0.3, y + h * 0.75], fill=siyah)


def _amblem_patlama(d, x, y, h, k):
    nk = []
    for j in range(24):
        a = math.radians(j * 15 - 90)
        rr = h * (1.0 if j % 2 == 0 else 0.62)
        nk.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(nk, fill=renk("#ffd60a"), outline=renk("#111111"), width=max(1, int(2.5 * k)))
    d.text((x, y), "!", font=font(("impact.ttf", 20, None), k), fill=renk("#e62429"), anchor="mm")


AMBLEMLER = {"kure": _amblem_kure, "orumcek": _amblem_orumcek, "kahraman": _amblem_patlama,
             "taktik": _amblem_nisangah, "ajan": _amblem_ajan, "blok": _amblem_kup,
             "arcade": _amblem_kol, "efsane": _amblem_kalkan, "lab": _amblem_element,
             "soygun": _amblem_kasa, "vadi": _amblem_kurt, "hamle": _amblem_maca}


# ------------------------------------------------------------------ çizim
def buyuk_harf(metin):
    """Türkçede i -> İ, ı -> I olmalı (Python'un upper() bunu bilmez)."""
    if DIL == "tr":
        metin = metin.replace("i", "İ").replace("ı", "I")
    return metin.upper()


def ciz(tema, islemler, n_dosya, aktif, boyut, resim=None):
    t = TANIMLAR[tema]
    ceviri = _dil.TEMA_METIN.get(DIL, {}).get(tema)
    if ceviri:
        t = dict(t, baslik=ceviri[0], alt=ceviri[1])
    k = boyut * 2 / TABAN           # 2x çizip küçülteceğiz
    S = int(boyut * 2)
    c = S / 2
    R, r = R_DIS * k, R_IC * k
    rnd = random.Random(tema)
    n = max(1, len(islemler))
    aci = 360 / n

    alt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    da = ImageDraw.Draw(alt)
    if t["golge"]:
        o = 12 * k
        da.ellipse([c - R + o, c - R + o, c + R + o, c + R + o], fill=renk(t["golge"]))

    # dairenin içi
    ic = Image.new("RGBA", (S, S), renk(t["zemin"]))
    di = ImageDraw.Draw(ic)
    if t["susle"]:
        _susle(t["susle"], di, S, k, rnd)

    dilim_katmani = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dilim_katmani)
    for i in range(len(islemler)):
        orta = -90 + i * aci
        if i == aktif:
            dolgu = t["aktif"]
        else:
            dolgu = t["dilim2"] if (t["dilim2"] and i % 2) else t["dilim"]
        if dolgu is None:
            continue
        dd.pieslice([c - R, c - R, c + R, c + R], orta - aci / 2, orta + aci / 2, fill=renk(dolgu))
    ic = Image.alpha_composite(ic, dilim_katmani)
    di = ImageDraw.Draw(ic)

    if len(islemler) > 1:
        for i in range(len(islemler)):
            a = math.radians(-90 + i * aci - aci / 2)
            di.line([(c + r * math.cos(a), c + r * math.sin(a)), (c + R * math.cos(a), c + R * math.sin(a))],
                    fill=renk(t["ayrac"]), width=max(1, int(t["ayrac_k"] * k)))
    if t["ag"] and len(islemler) > 2:  # örümcek ağı: kollar arasında hafif sarkan halkalar
        for oran in (0.12, 0.88):
            rr = r + (R - r) * oran
            for i in range(len(islemler)):
                a1 = math.radians(-90 + i * aci - aci / 2)
                a2 = math.radians(-90 + i * aci + aci / 2)
                am = (a1 + a2) / 2
                p1 = (c + rr * math.cos(a1), c + rr * math.sin(a1))
                p2 = (c + rr * math.cos(a2), c + rr * math.sin(a2))
                pm = (c + (rr - 9 * k) * math.cos(am), c + (rr - 9 * k) * math.sin(am))
                di.line([p1, pm, p2], fill=renk(t["ayrac"]), width=max(1, int(1.6 * k)), joint="curve")

    # etiketler
    fe, fn = font(t["f_etiket"], k), font(t["f_no"], k)
    rho = (R + r) / 2 + 4 * k
    genislik = min(2 * rho * math.sin(math.radians(aci / 2)) * 0.8, 140 * k) if n > 1 else 220 * k
    for i, isl in enumerate(islemler):
        a = math.radians(-90 + i * aci)
        x, y = c + rho * math.cos(a), c + rho * math.sin(a)
        etk = buyuk_harf(isl.etiket) if t["buyuk"] else isl.etiket
        etk = iki_satir(di, etk, fe, genislik)
        no = t["no_bicim"].format(i + 1) if i < 9 else ""
        renk_y = t["aktif_yazi"] if i == aktif else t["yazi"]
        renk_n = t["aktif_no"] if i == aktif else t["no"]
        satir = etk.count("\n") + 1
        y_no = y - (12 + 9 * (satir - 1)) * k
        y_et = y + (10 if satir == 1 else 14) * k
        if t["yazi_golge"]:
            g = 2 * k
            di.text((x + g, y_no + g), no, font=fn, fill=renk(t["yazi_golge"]), anchor="mm")
            di.multiline_text((x + g, y_et + g), etk, font=fe, fill=renk(t["yazi_golge"]), anchor="mm",
                              align="center", spacing=2 * k)
        di.text((x, y_no), no, font=fn, fill=renk(renk_n), anchor="mm")
        di.multiline_text((x, y_et), etk, font=fe, fill=renk(renk_y), anchor="mm", align="center",
                          spacing=2 * k)

    # merkez
    di.ellipse([c - r, c - r, c + r, c + r], fill=renk(t["merkez"]),
               outline=renk(t["merkez_cizgi"]) if t["merkez_cizgi"] else None,
               width=max(1, int(3 * k)))
    if t["susle"] == "blok":  # merkez de taş bloklar
        B = int(20 * k)
        for yy in range(int(c - r), int(c + r), B):
            for xx in range(int(c - r), int(c + r), B):
                if math.hypot(xx + B / 2 - c, yy + B / 2 - c) < r - B * 0.6:
                    di.rectangle([xx, yy, xx + B, yy + B],
                                 fill=renk(rnd.choice(["#6e6e6e", "#7b7b7b", "#616161", "#868686"])))
    bos = aktif is None or not (0 <= aktif < len(islemler))
    if resim is not None:  # kullanıcının resmi: ortada yuvarlak rozet
        cap = int(2 * r)
        rozet = ImageOps.fit(resim, (cap, cap), Image.LANCZOS).convert("RGBA")
        if not bos:
            rozet = Image.alpha_composite(rozet, Image.new("RGBA", (cap, cap), renk(t["merkez"], 190)))
        m = Image.new("L", (cap, cap), 0)
        ImageDraw.Draw(m).ellipse([0, 0, cap - 1, cap - 1], fill=255)
        ic.paste(rozet, (int(c - r), int(c - r)), m)
        di = ImageDraw.Draw(ic)
        di.ellipse([c - r, c - r, c + r, c + r], outline=renk(t["merkez_cizgi"] or t["cerceve"]),
                   width=max(1, int(3 * k)))
    fb, fa = font(t["f_baslik"], k), font(t["f_alt"], k)
    if bos:
        ust = t["baslik"]
        alt_yazi = t["alt"].format(n=n_dosya)
        fu = fb
    else:
        ust = buyuk_harf(islemler[aktif].etiket) if t["buyuk"] else islemler[aktif].etiket
        ust = iki_satir(di, ust, fa, 2 * r * 0.8)
        alt_yazi = islemler[aktif].kisa
        fu = fa
    amblem = AMBLEMLER.get(tema) if bos and resim is None else None
    if amblem:
        amblem(di, c, c - 36 * k, 25 * k, k)
        yu, ya = c + 14 * k, c + 48 * k
    else:
        yu, ya = c - 12 * k, c + 24 * k
    if not (bos and resim is not None):  # resim varken boşta sadece resim görünür
        if t["baslik_ayrik"] and fu is fb:
            sol, sag = t["baslik_ayrik"]
            if sol:
                di.text((c - 3 * k, yu), ust, font=fu, fill=renk(sol), anchor="mm")
            if sag:
                di.text((c + 3 * k, yu), ust, font=fu, fill=renk(sag), anchor="mm")
        if t["yazi_golge"]:
            di.multiline_text((c + 2 * k, yu + 2 * k), ust, font=fu, fill=renk(t["yazi_golge"]),
                              anchor="mm", align="center")
        di.multiline_text((c, yu), ust, font=fu, fill=renk(t["baslik_renk"]), anchor="mm", align="center",
                          spacing=2 * k)
        di.text((c, ya), alt_yazi, font=fa, fill=renk(t["alt_renk"]), anchor="mm")

    # daireye kırp, çerçeve
    maske = Image.new("L", (S, S), 0)
    ImageDraw.Draw(maske).ellipse([c - R, c - R, c + R, c + R], fill=255)
    alt.paste(ic, (0, 0), maske)
    da = ImageDraw.Draw(alt)
    if t["cerceve_k"]:
        da.ellipse([c - R, c - R, c + R, c + R], outline=renk(t["cerceve"]), width=int(t["cerceve_k"] * k))
    if t["son_susle"]:
        _son_susle(t["son_susle"], da, c, k, t)

    kucuk = alt.resize((boyut, boyut), Image.LANCZOS)
    sonuc = Image.new("RGB", (boyut, boyut), ANAHTAR)
    sonuc.paste(kucuk.convert("RGB"), (0, 0), kucuk.getchannel("A").point(lambda v: 255 if v >= 110 else 0))
    return sonuc


def _one_getir(pencere):
    try:
        pencere.update_idletasks()
        hwnd = ctypes.windll.user32.GetAncestor(pencere.winfo_id(), 2)
        ctypes.windll.user32.SetForegroundWindow(hwnd)
    except Exception:
        pass
    pencere.lift()
    pencere.focus_force()


# ------------------------------------------------------------------ pencere
class Secici:
    def __init__(self, kok, dosyalar, islemler, tema, sec_cb, tema_cb=None, kapat_cb=None, dil_cb=None):
        self.kok = kok
        self.dosyalar = [Path(d) for d in dosyalar]
        self.islemler = islemler
        self.tema = tema if tema in TANIMLAR else TEMALAR[0]
        self.sec_cb, self.tema_cb, self.kapat_cb, self.dil_cb = sec_cb, tema_cb, kapat_cb, dil_cb
        self.win = None
        self.secili = 0
        self._ac()

    def _ac(self):
        self.win = w = tk.Toplevel(self.kok)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        w.configure(bg=ANAHTAR_HEX)
        w.attributes("-transparentcolor", ANAHTAR_HEX)
        olcek = w.winfo_fpixels("1i") / 96.0
        self.boyut = int(TABAN * max(1.0, olcek))
        self.resim = tema_resmi(self.tema)
        self.onbellek = {}
        mx, my = w.winfo_pointerx(), w.winfo_pointery()
        x = min(max(mx - self.boyut // 2, 0), w.winfo_screenwidth() - self.boyut)
        y = min(max(my - self.boyut // 2, 0), w.winfo_screenheight() - self.boyut)
        w.geometry(f"{self.boyut}x{self.boyut}+{x}+{y}")
        self.etiket = tk.Label(w, bd=0, highlightthickness=0, bg=ANAHTAR_HEX)
        self.etiket.pack()
        self.secili = min(self.secili, len(self.islemler) - 1)
        self.vurgula(self.secili)

        self.etiket.bind("<Motion>", self._hareket)
        self.etiket.bind("<Button-1>", self._tik)
        self.etiket.bind("<Button-3>", lambda e: self.kapat())
        w.bind("<Escape>", lambda e: self.kapat())
        w.bind("<Tab>", lambda e: self.sonraki_tema(1))
        for ad in ("<Shift-Tab>", "<ISO_Left_Tab>"):
            try:
                w.bind(ad, lambda e: self.sonraki_tema(-1))
            except tk.TclError:
                pass
        w.bind("<Return>", lambda e: self.sec(self.secili))
        for tus in ("l", "L"):  # dil değiştir (Türkçe / English)
            w.bind(tus, lambda e: self.dil_degistir())
        w.bind("<space>", lambda e: self.sec(self.secili))
        for tus, yon in (("<Down>", 1), ("<Right>", 1), ("<Up>", -1), ("<Left>", -1)):
            w.bind(tus, lambda e, y=yon: self._kaydir(y))
        for n in range(1, 10):
            w.bind(str(n), lambda e, n=n: self.sec(n - 1))
        self._odak_aldi = False  # hiç odak almadıysa (arka plandan açıldıysa) kendiliğinden kapanmasın
        w.bind("<FocusIn>", lambda e: setattr(self, "_odak_aldi", True))
        w.bind("<FocusOut>", lambda e: w.after(200, lambda: self._odak_kontrol(w)))
        w.after(10, lambda: _one_getir(w))
        self._sira = list(range(len(self.islemler)))
        w.after(60, lambda: self._onceden_ciz(w))

    def _goruntu(self, aktif):
        if aktif not in self.onbellek:
            self.onbellek[aktif] = ImageTk.PhotoImage(
                ciz(self.tema, self.islemler, len(self.dosyalar), aktif, self.boyut, self.resim))
        return self.onbellek[aktif]

    def _onceden_ciz(self, w):
        if self.win is not w or not self._sira:
            return
        self._goruntu(self._sira.pop(0))
        w.after(1, lambda: self._onceden_ciz(w))

    def vurgula(self, i):
        if self.win is not None:
            self.etiket.configure(image=self._goruntu(i))

    def _dilim(self, ex, ey):
        olcek = self.boyut / TABAN
        c = self.boyut / 2
        dx, dy = ex - c, ey - c
        u = math.hypot(dx, dy) / olcek
        if u < R_IC or u > R_DIS:
            return None, u
        n = len(self.islemler)
        derece = math.degrees(math.atan2(dy, dx))  # ekran: saat yönü
        return int(round((derece + 90) / (360 / n))) % n, u

    def _hareket(self, e):
        i, _ = self._dilim(e.x, e.y)
        self.etiket.configure(cursor="hand2" if i is not None else "")
        if i is not None and i != self.secili:
            self.secili = i
            self.vurgula(i)

    def _tik(self, e):
        i, u = self._dilim(e.x, e.y)
        if i is not None:
            self.sec(i)
        elif u < R_IC:
            self.sonraki_tema(1)  # merkeze tıklamak temayı değiştirir

    def _odak_kontrol(self, w):
        try:
            if self._odak_aldi and self.win is w and w.winfo_exists() and w.focus_displayof() is None:
                self.kapat()
        except Exception:
            pass

    def _kaydir(self, yon):
        if self.islemler:
            self.secili = (self.secili + yon) % len(self.islemler)
            self.vurgula(self.secili)

    def sec(self, i):
        if 0 <= i < len(self.islemler):
            islem = self.islemler[i]
            self.kapat()
            self.sec_cb(islem.anahtar, self.dosyalar)

    def kapat(self):
        if self.win is not None:
            try:
                self.win.destroy()
            except Exception:
                pass
            self.win = None
            if self.kapat_cb:
                self.kapat_cb()

    def dil_degistir(self):
        if not self.dil_cb:
            return "break"
        self.dil_cb()
        eski, self.win = self.win, None
        eski.destroy()
        self._ac()
        return "break"

    def sonraki_tema(self, yon):
        self.tema = TEMALAR[(TEMALAR.index(self.tema) + yon) % len(TEMALAR)]
        if self.tema_cb:
            self.tema_cb(self.tema)
        eski, self.win = self.win, None
        eski.destroy()
        self._ac()
        return "break"


if __name__ == "__main__":  # önizleme: python secim.py [tema]
    import sys
    sys.path.insert(0, str(UYG))
    import donustur
    from donustur import uygun_islemler
    if len(sys.argv) > 2 and sys.argv[2] in _dil.DILLER:  # python secim.py kahraman en
        DIL = donustur.DIL = sys.argv[2]
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    kok = tk.Tk()
    kok.withdraw()
    ornek = ["tatil.CR2", "kedi.png"]
    Secici(kok, ornek, uygun_islemler(ornek), sys.argv[1] if len(sys.argv) > 1 else "taktik",
           lambda isl, d: print("SEÇİLDİ", isl), kapat_cb=kok.destroy)
    kok.mainloop()
