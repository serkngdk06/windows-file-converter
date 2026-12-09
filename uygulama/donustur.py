# -*- coding: utf-8 -*-
"""Dosya Dönüştürücü - çekirdek.

Kullanım:
  pythonw donustur.py kuyruk <islem> <dosya>      (sağ tık menüsü, her dosya için bir kez çağrılır)
  pythonw donustur.py calistir <islem> <liste.txt> (kısayol ekranı)
  python  donustur.py model-indir                  (arka plan silme modelini önceden indirir)
"""
import os
import sys
import json
import time
import queue
import subprocess
import threading
import traceback
from pathlib import Path

UYG = Path(__file__).resolve().parent
MOTOR = UYG.parent
AYAR_DOSYA = MOTOR / "ayarlar.json"
KUYRUK = MOTOR / "kuyruk"
GUNLUK = MOTOR / "hatalar.log"
os.environ.setdefault("U2NET_HOME", str(MOTOR / "modeller"))
sys.path.insert(0, str(UYG))
import dil as _dil  # noqa: E402
DIL = "tr"


def _(anahtar, **kw):
    """Etkin dilde arayüz metni."""
    return _dil.metin(DIL, anahtar, **kw)

VARSAYILAN = {
    "dil": None,          # None: Windows diline göre (tr / en)
    "tema": "taktik",
    "jpg_kalite": 92,
    "kucult_px": 1920,
    "kucult_kalite": 80,
    "mp3_bitrate": "192k",
    "gif_genislik": 480,
    "gif_fps": 12,
    "gif_en_fazla_sn": 0,
    "arkaplan_modeli": "isnet-general-use",
    "pdf_dpi": 150,
    "pdf_jpg_dpi": 200,
    "pdf_sikistir_dpi": 120,
    "pdf_sikistir_kalite": 70,
}

RAW = {".cr2", ".cr3", ".crw", ".nef", ".nrw", ".arw", ".srf", ".sr2", ".dng", ".orf",
       ".rw2", ".raf", ".pef", ".srw", ".x3f", ".3fr", ".erf", ".kdc", ".mrw", ".rwl", ".iiq"}
RESIM = {".jpg", ".jpeg", ".jfif", ".png", ".webp", ".heic", ".heif", ".bmp",
         ".tif", ".tiff", ".gif"} | RAW
VIDEO = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".flv", ".3gp",
         ".mts", ".m2ts", ".mpg", ".mpeg"}
SES = {".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma", ".opus", ".aiff", ".aif", ".amr"}
WORD = {".doc", ".docx", ".docm", ".rtf", ".odt", ".txt", ".wpd"}
EXCEL = {".xls", ".xlsx", ".xlsm", ".xlsb", ".ods", ".csv"}
SUNUM = {".ppt", ".pptx", ".pptm", ".pps", ".ppsx", ".odp"}
BELGE = WORD | EXCEL | SUNUM
PDF = {".pdf"}
ARSIV = {".zip"}


class Islem:
    def __init__(self, anahtar, etiket, kisa, kategori, uzantilar, toplu=False):
        self.anahtar = anahtar      # menü/komut adı
        self._etiket = etiket       # Türkçe ad (dil.py'de karşılığı yoksa)
        self._kisa = kisa
        self.kategori = kategori    # RESİM / VİDEO & SES
        self.uzantilar = uzantilar  # hangi dosyalarda görünür
        self.toplu = toplu          # tüm dosyalar tek çıktıya mı gider (PDF)
        self.px = 1920

    @property
    def etiket(self):  # menüde görünen yazı (etkin dilde)
        try:
            return _dil.islem_metni(DIL, self.anahtar)[0]
        except KeyError:
            return self._etiket

    @property
    def kisa(self):  # ekranda küçük açıklama
        try:
            return _dil.islem_metni(DIL, self.anahtar)[1].format(px=self.px)
        except KeyError:
            return self._kisa


ISLEMLER = [
    Islem("jpg", "JPG'ye çevir", ".jpg", "RESİM", RESIM - {".jpg", ".jpeg"}),
    Islem("png", "PNG'ye çevir", ".png", "RESİM", RESIM - {".png"}),
    Islem("arkaplan", "Arka planı sil", "şeffaf .png", "RESİM", RESIM),
    Islem("kucult", "Küçült / sıkıştır", "1920 px", "RESİM", RESIM),
    Islem("pdf", "PDF yap", "tek .pdf", "RESİM", RESIM, toplu=True),
    Islem("exif", "Konum / EXIF sil", "gizlilik", "RESİM", RESIM - RAW),
    Islem("mp3", "Sesi MP3 yap", ".mp3", "VİDEO & SES", VIDEO | SES),
    Islem("gif", "GIF'e çevir", ".gif", "VİDEO & SES", VIDEO),
    Islem("mp4", "MP4'e çevir", ".mp4", "VİDEO & SES", VIDEO - {".mp4"}),
    Islem("belgepdf", "PDF'e çevir", ".pdf", "BELGE", BELGE),
    Islem("pdfword", "Word'e çevir", ".docx", "BELGE", PDF),
    Islem("pdfjpg", "Sayfaları JPG yap", ".jpg", "BELGE", PDF),
    Islem("pdfsikistir", "PDF'i sıkıştır", "küçük .pdf", "BELGE", PDF),
    Islem("pdfbirlestir", "PDF'leri birleştir", "tek .pdf", "BELGE", PDF, toplu=True),
    Islem("pdfsifrele", "PDF'e şifre koy", "şifreli .pdf", "BELGE", PDF),
    Islem("pdfsifrekaldir", "PDF şifresini kaldır", "şifresiz .pdf", "BELGE", PDF),
    Islem("zip", "ZIP yap", "tek .zip", "ARŞİV", RESIM | VIDEO | SES | BELGE | PDF, toplu=True),
    Islem("zipac", "ZIP'i aç", "klasöre", "ARŞİV", ARSIV),
]
ISLEM = {i.anahtar: i for i in ISLEMLER}


# ---------------------------------------------------------------- ayarlar
def ayarlar():
    a = dict(VARSAYILAN)
    try:
        a.update(json.loads(AYAR_DOSYA.read_text(encoding="utf-8")))
    except Exception:
        pass
    global DIL
    DIL = a.get("dil") if a.get("dil") in _dil.DILLER else _dil.sistem_dili()
    a["dil"] = DIL
    ISLEM["kucult"].px = a["kucult_px"]
    return a


def ayar_kaydet(a):
    MOTOR.mkdir(parents=True, exist_ok=True)
    AYAR_DOSYA.write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding="utf-8")


def uygun_islemler(dosyalar):
    uz = {Path(d).suffix.lower() for d in dosyalar}
    return [i for i in ISLEMLER if uz & i.uzantilar]


# ---------------------------------------------------------------- yardımcılar
def benzersiz(p: Path) -> Path:
    if not p.exists():
        return p
    n = 1
    while True:
        q = p.with_name(f"{p.stem} ({n}){p.suffix}")
        if not q.exists():
            return q
        n += 1


def resim_ac(p: Path):
    from PIL import Image, ImageOps
    uz = p.suffix.lower()
    if uz in RAW:
        import rawpy
        with rawpy.imread(str(p)) as r:
            rgb = r.postprocess(use_camera_wb=True, output_bps=8)
        return Image.fromarray(rgb)
    if uz in {".heic", ".heif"}:
        import pillow_heif
        pillow_heif.register_heif_opener()
    im = Image.open(p)
    try:
        im.seek(0)
    except Exception:
        pass
    return ImageOps.exif_transpose(im)


def rgb_yap(im):
    from PIL import Image
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        zemin = Image.new("RGB", im.size, (255, 255, 255))
        zemin.paste(im, mask=im.getchannel("A"))
        return zemin
    return im if im.mode == "RGB" else im.convert("RGB")


def jpg_kaydet(im, hedef, kalite, bilgi=None):
    bilgi = bilgi or {}
    ek = {}
    if bilgi.get("icc_profile"):
        ek["icc_profile"] = bilgi["icc_profile"]
    if bilgi.get("exif"):
        ek["exif"] = bilgi["exif"]
    try:
        im.save(hedef, "JPEG", quality=kalite, optimize=True, **ek)
    except Exception:
        im.save(hedef, "JPEG", quality=kalite, optimize=True)


def ffmpeg(*args):
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([exe, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=0x08000000)
    if r.returncode != 0:
        hata = (r.stderr or "").strip()
        if "matches no streams" in hata or "does not contain any stream" in hata:
            raise RuntimeError(_("ses_yok"))
        raise RuntimeError(hata.splitlines()[-1] if hata else _("ffmpeg_kod", kod=r.returncode))


# ---------------------------------------------------------------- işlemler
_rembg_oturum = None


def yap_jpg(p, a):
    im = resim_ac(p)
    hedef = benzersiz(p.with_suffix(".jpg"))
    jpg_kaydet(rgb_yap(im), hedef, a["jpg_kalite"], im.info)
    return hedef


def yap_png(p, a):
    im = resim_ac(p)
    if im.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    hedef = benzersiz(p.with_suffix(".png"))
    ek = {"icc_profile": im.info["icc_profile"]} if im.info.get("icc_profile") else {}
    im.save(hedef, "PNG", optimize=True, **ek)
    return hedef


def yap_arkaplan(p, a):
    global _rembg_oturum
    from rembg import remove, new_session
    if _rembg_oturum is None:
        _rembg_oturum = new_session(a["arkaplan_modeli"])
    im = resim_ac(p)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    sonuc = remove(im, session=_rembg_oturum)
    hedef = benzersiz(p.with_name(p.stem + "_arkaplansiz.png"))
    sonuc.save(hedef, "PNG", optimize=True)
    return hedef


def yap_kucult(p, a):
    from PIL import Image
    im = resim_ac(p)
    px = int(a["kucult_px"])
    im.thumbnail((px, px), Image.LANCZOS)
    if "A" in im.getbands() or (im.mode == "P" and "transparency" in im.info):
        hedef = benzersiz(p.with_name(p.stem + "_kucuk.png"))
        im.save(hedef, "PNG", optimize=True)
    else:
        hedef = benzersiz(p.with_name(p.stem + "_kucuk.jpg"))
        jpg_kaydet(rgb_yap(im), hedef, a["kucult_kalite"],
                   {"icc_profile": im.info.get("icc_profile")})
    return hedef


def yap_exif(p, a):
    from PIL import Image, ImageOps
    uz = p.suffix.lower()
    if uz in {".heic", ".heif"}:
        import pillow_heif
        pillow_heif.register_heif_opener()
    im = Image.open(p)
    icc = im.info.get("icc_profile")
    ek = {"icc_profile": icc} if icc else {}
    yon = im.getexif().get(0x0112, 1)
    if uz in {".jpg", ".jpeg", ".jfif"}:
        hedef = benzersiz(p.with_name(p.stem + "_temiz.jpg"))
        if yon in (None, 1):
            im.save(hedef, "JPEG", quality="keep", **ek)  # yeniden sıkıştırmadan kaliteyi korur
        else:
            ImageOps.exif_transpose(im).save(hedef, "JPEG", quality=95, **ek)
        return hedef
    im = ImageOps.exif_transpose(im)
    if uz == ".png":
        hedef = benzersiz(p.with_name(p.stem + "_temiz.png"))
        im.save(hedef, "PNG", optimize=True, **ek)
    elif uz == ".webp":
        hedef = benzersiz(p.with_name(p.stem + "_temiz.webp"))
        im.save(hedef, "WEBP", quality=95, **ek)
    else:  # heic, tif, bmp, gif -> temiz jpg
        hedef = benzersiz(p.with_name(p.stem + "_temiz.jpg"))
        jpg_kaydet(rgb_yap(im), hedef, a["jpg_kalite"], {"icc_profile": icc})
    return hedef


def yap_pdf(dosyalar, a, ilerleme):
    sirali = sorted(dosyalar, key=lambda d: d.name.lower())
    sayfalar = []
    for n, p in enumerate(sirali, 1):
        ilerleme(n, len(sirali), p)
        sayfalar.append(rgb_yap(resim_ac(p)))
    ad = sirali[0].stem + ".pdf" if len(sirali) == 1 else "Birlesik.pdf"
    hedef = benzersiz(sirali[0].with_name(ad))
    sayfalar[0].save(hedef, "PDF", save_all=True, append_images=sayfalar[1:],
                     resolution=float(a["pdf_dpi"]))
    return hedef


def yap_mp3(p, a):
    hedef = benzersiz(p.with_suffix(".mp3"))
    ffmpeg("-i", p, "-map", "0:a:0", "-vn", "-c:a", "libmp3lame", "-b:a", a["mp3_bitrate"], hedef)
    return hedef


def yap_gif(p, a):
    hedef = benzersiz(p.with_suffix(".gif"))
    sure = ["-t", str(a["gif_en_fazla_sn"])] if a.get("gif_en_fazla_sn") else []
    filtre = (f"fps={a['gif_fps']},scale={a['gif_genislik']}:-1:flags=lanczos,"
              "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4")
    ffmpeg(*sure, "-i", p, "-vf", filtre, "-loop", "0", hedef)
    return hedef


def yap_mp4(p, a):
    hedef = benzersiz(p.with_suffix(".mp4"))
    ffmpeg("-i", p, "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-crf", "23", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", hedef)
    return hedef


# --- Office (Word / Excel / PowerPoint) ile PDF: bilgisayardaki Office kullanılır
_office = {}


def _office_uygulama(ad):
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    if ad not in _office:
        try:
            uyg = win32com.client.DispatchEx(f"{ad}.Application")
        except Exception:
            raise RuntimeError(_("office_yok", ad=ad))
        try:
            uyg.DisplayAlerts = 0
            if ad != "PowerPoint":
                uyg.Visible = False
        except Exception:
            pass
        _office[ad] = uyg
    return _office[ad]


def office_kapat():
    for uyg in _office.values():
        try:
            uyg.Quit()
        except Exception:
            pass
    _office.clear()


def yap_belgepdf(p, a):
    hedef = benzersiz(p.with_suffix(".pdf"))
    uz = p.suffix.lower()
    if uz in WORD:
        word = _office_uygulama("Word")
        belge = word.Documents.Open(str(p), ConfirmConversions=False, ReadOnly=True,
                                    AddToRecentFiles=False, Visible=False)
        try:
            belge.ExportAsFixedFormat(str(hedef), 17)  # 17 = PDF
        finally:
            belge.Close(False)
    elif uz in EXCEL:
        excel = _office_uygulama("Excel")
        kitap = excel.Workbooks.Open(str(p), ReadOnly=True, AddToMru=False)
        try:
            kitap.ExportAsFixedFormat(0, str(hedef))  # 0 = PDF
        finally:
            kitap.Close(False)
    else:
        ppt = _office_uygulama("PowerPoint")
        sunum = ppt.Presentations.Open(str(p), ReadOnly=True, Untitled=False, WithWindow=False)
        try:
            sunum.SaveAs(str(hedef), 32)  # 32 = PDF
        finally:
            sunum.Close()
    return hedef


def yap_pdfword(p, a):
    from pdf2docx import Converter
    hedef = benzersiz(p.with_suffix(".docx"))
    cv = Converter(str(p))
    try:
        cv.convert(str(hedef))
    finally:
        cv.close()
    return hedef


def yap_pdfjpg(p, a):
    import pymupdf as fitz
    with fitz.open(str(p)) as pdf:
        if pdf.needs_pass:
            raise RuntimeError(_("pdf_sifreli"))
        sayfa_sayisi = len(pdf)
        if sayfa_sayisi == 1:
            hedefler = [benzersiz(p.with_suffix(".jpg"))]
        else:
            klasor = benzersiz(p.with_name(p.stem + "_sayfalar"))
            klasor.mkdir()
            hedefler = [klasor / f"{p.stem}_{n:0{len(str(sayfa_sayisi))}d}.jpg"
                        for n in range(1, sayfa_sayisi + 1)]
        for sayfa, hedef in zip(pdf, hedefler):
            pix = sayfa.get_pixmap(dpi=int(a["pdf_jpg_dpi"]), alpha=False)
            pix.save(str(hedef), jpg_quality=int(a["jpg_kalite"]))
    return hedefler[0] if sayfa_sayisi == 1 else hedefler[0].parent


def yap_pdfsikistir(p, a):
    """Resimleri küçültüp yeniden sıkıştırır, kullanılmayan nesneleri ve yazı tipi fazlasını atar."""
    import pymupdf as fitz
    hedef = benzersiz(p.with_name(p.stem + "_kucuk.pdf"))
    with fitz.open(str(p)) as pdf:
        if pdf.needs_pass:
            raise RuntimeError(_("pdf_sifreli"))
        dpi = int(a["pdf_sikistir_dpi"])
        try:
            pdf.rewrite_images(dpi_threshold=dpi + 15, dpi_target=dpi,
                               quality=int(a["pdf_sikistir_kalite"]), lossy=True, lossless=True,
                               bitonal=False, color=True, gray=True)
        except Exception:
            pass  # eski PyMuPDF ya da sorunlu resim: yalnızca yapısal sıkıştırma yapılır
        try:
            pdf.subset_fonts()
        except Exception:
            pass
        try:
            pdf.save(str(hedef), garbage=4, deflate=True, deflate_images=True, deflate_fonts=True,
                     clean=True, use_objstms=1)
        except TypeError:
            pdf.save(str(hedef), garbage=4, deflate=True, clean=True)
    eski, yeni = p.stat().st_size, hedef.stat().st_size
    if yeni >= eski * 0.97:
        hedef.unlink()
        raise RuntimeError(_("pdf_zaten_kucuk"))
    return hedef


def yap_pdfbirlestir(dosyalar, a, ilerleme):
    import pymupdf as fitz
    sirali = sorted(dosyalar, key=lambda d: d.name.lower())
    hedef = benzersiz(sirali[0].with_name("Birlesik.pdf"))
    with fitz.open() as cikti:
        for n, p in enumerate(sirali, 1):
            ilerleme(n, len(sirali), p)
            with fitz.open(str(p)) as kaynak:
                cikti.insert_pdf(kaynak)
        cikti.save(str(hedef), garbage=3, deflate=True)
    return hedef


def yap_pdfsifrele(p, a):
    """PDF'i parola ile korur; dosyayı açmak için parola gerekir."""
    import pymupdf as fitz
    sifre = a.get("pdf_sifre") or ""
    if not sifre:
        raise RuntimeError(_("pdf_sifre_gerekli"))
    hedef = benzersiz(p.with_name(p.stem + "_sifreli.pdf"))
    with fitz.open(str(p)) as pdf:
        if pdf.needs_pass:
            raise RuntimeError(_("pdf_sifreli"))
        pdf.save(str(hedef), encryption=fitz.PDF_ENCRYPT_AES_256,
                 user_pw=sifre, owner_pw=sifre)
    return hedef


def yap_pdfsifrekaldir(p, a):
    """PDF'in parola korumasını kaldırır; parola a'dan gelir."""
    import pymupdf as fitz
    sifre = a.get("pdf_sifre") or ""
    hedef = benzersiz(p.with_name(p.stem + "_sifresiz.pdf"))
    with fitz.open(str(p)) as pdf:
        if not pdf.is_encrypted:
            raise RuntimeError(_("pdf_sifresiz"))
        if pdf.needs_pass and not pdf.authenticate(sifre):
            raise RuntimeError(_("pdf_sifre_yanlis"))
        pdf.save(str(hedef), encryption=fitz.PDF_ENCRYPT_NONE)
    return hedef


def yap_zip(dosyalar, a, ilerleme):
    import zipfile
    sirali = sorted(dosyalar, key=lambda d: d.name.lower())
    klasor = sirali[0].parent
    ad = sirali[0].stem if len(sirali) == 1 else (klasor.name or "Arsiv")
    hedef = benzersiz(klasor / f"{ad}.zip")
    # Zaten sıkıştırılmış biçimleri tekrar sıkıştırmak zaman kaybı: olduğu gibi koy
    sikistirma = {".bmp", ".tif", ".tiff", ".wav", ".aiff", ".aif"} | WORD | EXCEL | SUNUM
    kullanilan = set()
    try:
        with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for n, p in enumerate(sirali, 1):
                ilerleme(n, len(sirali), p)
                arcad, k = p.name, 1
                while arcad.lower() in kullanilan:  # farklı klasörlerden aynı adlı dosyalar
                    arcad = f"{p.stem} ({k}){p.suffix}"
                    k += 1
                kullanilan.add(arcad.lower())
                uz = p.suffix.lower()
                yontem = zipfile.ZIP_DEFLATED if uz in sikistirma or uz not in (RESIM | VIDEO | SES | PDF) \
                    else zipfile.ZIP_STORED
                z.write(p, arcad, compress_type=yontem)
    except Exception:
        hedef.unlink(missing_ok=True)
        raise
    return hedef


def yap_zipac(p, a):
    import shutil
    import zipfile
    hedef = benzersiz(p.with_suffix(""))
    with zipfile.ZipFile(p) as z:
        if any(bilgi.flag_bits & 0x1 for bilgi in z.infolist()):
            raise RuntimeError(_("zip_sifreli"))
        kok = hedef.resolve()
        for bilgi in z.infolist():  # klasörün dışına yazmaya çalışan girdileri reddet
            yol = (kok / bilgi.filename).resolve()
            if yol != kok and kok not in yol.parents:
                raise RuntimeError(_("zip_guvensiz", ad=bilgi.filename))
        hedef.mkdir()
        try:
            z.extractall(hedef)
        except Exception:
            shutil.rmtree(hedef, ignore_errors=True)
            raise
    # İçinde tek bir klasör varsa iç içe klasör olmasın
    icerik = list(hedef.iterdir())
    if len(icerik) == 1 and icerik[0].is_dir():
        gecici = hedef.with_name(hedef.name + "_tmp_ac")
        hedef.rename(gecici)
        ic = gecici / icerik[0].name
        son = benzersiz(hedef.with_name(icerik[0].name))
        ic.rename(son)
        gecici.rmdir()
        hedef = son
    return hedef


YAPICILAR = {"jpg": yap_jpg, "png": yap_png, "arkaplan": yap_arkaplan, "kucult": yap_kucult,
             "exif": yap_exif, "mp3": yap_mp3, "gif": yap_gif, "mp4": yap_mp4,
             "belgepdf": yap_belgepdf, "pdfword": yap_pdfword, "pdfjpg": yap_pdfjpg,
             "pdfsikistir": yap_pdfsikistir, "pdfsifrele": yap_pdfsifrele,
             "pdfsifrekaldir": yap_pdfsifrekaldir, "zipac": yap_zipac}
TOPLU_YAPICILAR = {"pdf": yap_pdf, "pdfbirlestir": yap_pdfbirlestir, "zip": yap_zip}


# ---------------------------------------------------------------- iş yürütücü
def isle(islem, dosyalar, ek_kaynak=None, bildir=lambda *a: None, ayar_ek=None):
    """Dosyaları işler. bildir(olay, veri) ile ilerleme yollar. (tamam, hatalar) döner."""
    a = ayarlar()
    if ayar_ek:  # parola gibi yalnızca o an geçerli ek ayarlar (ayarlar.json'a yazılmaz)
        a.update(ayar_ek)
    tanim = ISLEM[islem]
    dosyalar = [Path(d) for d in dosyalar]
    tamam, hatalar = [], []

    def uygun(p):
        if not p.is_file():
            hatalar.append((p, _("dosya_yok")))
            return False
        if p.suffix.lower() not in tanim.uzantilar:
            hatalar.append((p, _("uygulanmaz", uz=p.suffix)))
            return False
        return True

    if tanim.toplu:
        uygunlar = [p for p in dosyalar if uygun(p)]
        if uygunlar:
            try:
                tamam.append(TOPLU_YAPICILAR[islem](uygunlar, a,
                                                    lambda n, t, p: bildir("ilerle", (n, t, p))))
            except Exception as e:
                hatalar.append((uygunlar[0], str(e)))
                gunluge_yaz(islem, uygunlar[0])
        return tamam, hatalar

    i = 0
    while True:
        if ek_kaynak:
            dosyalar.extend(ek_kaynak())
        if i >= len(dosyalar):
            if ek_kaynak:
                time.sleep(0.4)
                yeni = ek_kaynak()
                if yeni:
                    dosyalar.extend(yeni)
                    continue
            break
        p = dosyalar[i]
        i += 1
        bildir("ilerle", (i, len(dosyalar), p))
        if not uygun(p):
            continue
        try:
            tamam.append(YAPICILAR[islem](p, a))
        except Exception as e:
            hatalar.append((p, hata_metni(e)))
            gunluge_yaz(islem, p)
    office_kapat()
    return tamam, hatalar


def hata_metni(e):
    metin = str(e) or e.__class__.__name__
    if "com_error" in e.__class__.__name__ or metin.startswith("(-2"):
        return _("office_acamadi")
    return metin


def gunluge_yaz(islem, p):
    try:
        with open(GUNLUK, "a", encoding="utf-8") as f:
            f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] {islem} {p}\n{traceback.format_exc()}")
    except Exception:
        pass


# ---------------------------------------------------------------- ilerleme penceresi
def sifre_sor(islem, pencere):
    """PDF parolasını sorar; iptal edilirse None döner."""
    from tkinter import messagebox, simpledialog
    soru = _("pdf_sifre_sor") if islem == "pdfsifrele" else _("pdf_sifre_gir")
    while True:
        sifre = simpledialog.askstring(_("uygulama"), soru, show="*", parent=pencere)
        if sifre is None:  # iptal
            return None
        if sifre or islem != "pdfsifrele":
            return sifre
        messagebox.showwarning(_("uygulama"), _("pdf_sifre_gerekli"), parent=pencere)


def pencereli_calistir(islem, dosyalar, ek_kaynak=None):
    import tkinter as tk
    from tkinter import ttk

    olaylar = queue.Queue()
    ayarlar()  # etkin dili yükle
    tanim = ISLEM[islem]
    kok = tk.Tk()
    kok.title(_("uygulama"))
    kok.configure(bg="#1c1f24")
    kok.attributes("-topmost", True)
    kok.resizable(False, False)
    simge = MOTOR / "simge.ico"
    if simge.exists():
        try:
            kok.iconbitmap(str(simge))
        except Exception:
            pass
    ayar_ek = None
    if islem in ("pdfsifrele", "pdfsifrekaldir"):
        kok.withdraw()  # önce yalnızca parola penceresi görünsün
        sifre = sifre_sor(islem, kok)
        if sifre is None:  # kullanıcı iptal etti
            kok.destroy()
            return
        ayar_ek = {"pdf_sifre": sifre}
        kok.deiconify()
    G, Y = 460, 150
    kok.geometry(f"{G}x{Y}+{kok.winfo_screenwidth() - G - 30}+{kok.winfo_screenheight() - Y - 90}")
    stil = ttk.Style(kok)
    stil.theme_use("clam")
    stil.configure("D.Horizontal.TProgressbar", troughcolor="#2a2f36", background="#4f8cff",
                   bordercolor="#2a2f36", lightcolor="#4f8cff", darkcolor="#4f8cff")
    baslik = tk.Label(kok, text=f"{tanim.etiket}…", bg="#1c1f24", fg="#ffffff",
                      font=("Segoe UI Semibold", 12), anchor="w")
    baslik.pack(fill="x", padx=16, pady=(14, 2))
    alt = tk.Label(kok, text=_("hazirlaniyor"), bg="#1c1f24", fg="#9aa4b2",
                   font=("Segoe UI", 9), anchor="w")
    alt.pack(fill="x", padx=16)
    cubuk = ttk.Progressbar(kok, style="D.Horizontal.TProgressbar", mode="indeterminate")
    cubuk.pack(fill="x", padx=16, pady=10)
    cubuk.start(12)
    dugmeler = tk.Frame(kok, bg="#1c1f24")
    dugmeler.pack(fill="x", padx=16)

    def is_parcacigi():
        try:
            sonuc = isle(islem, dosyalar, ek_kaynak, lambda o, v: olaylar.put((o, v)), ayar_ek)
        except Exception as e:
            sonuc = ([], [(Path("?"), str(e))])
            gunluge_yaz(islem, "?")
        olaylar.put(("bitti", sonuc))

    def dugme(yazi, komut, ana=False):
        b = tk.Button(dugmeler, text=yazi, command=komut, relief="flat", cursor="hand2",
                      bg="#4f8cff" if ana else "#2a2f36", fg="#ffffff",
                      activebackground="#6a9dff", activeforeground="#ffffff",
                      font=("Segoe UI", 9), padx=12, pady=3, bd=0)
        b.pack(side="right", padx=(6, 0))
        return b

    def bitir(tamam, hatalar):
        cubuk.stop()
        cubuk.configure(mode="determinate", maximum=1, value=1)
        if not hatalar:
            baslik.configure(text=_("n_hazir", n=len(tamam)))
            alt.configure(text=tamam[0].name if len(tamam) == 1 else _("kaydedildi", yer=tamam[0].parent))
        else:
            baslik.configure(text=_("tamam_hata", n=len(tamam), h=len(hatalar)), fg="#ffb4a8")
            ilk = hatalar[0]
            alt.configure(text=f"{ilk[0].name}: {ilk[1]}"[:90])
            kok.geometry(f"{G}x{Y + 10}")
        dugme(_("kapat"), kok.destroy)
        if tamam:
            dugme(_("klasoru_ac"), lambda: (subprocess.Popen(["explorer", "/select,", str(tamam[0])]),
                                         kok.destroy()), ana=True)
        if hatalar and GUNLUK.exists():
            dugme(_("ayrintilar"), lambda: os.startfile(GUNLUK))
        if not hatalar:
            kok.after(6000, kok.destroy)

    def dongu():
        try:
            while True:
                olay, veri = olaylar.get_nowait()
                if olay == "ilerle":
                    n, t, p = veri
                    if t > 1:
                        if str(cubuk.cget("mode")) != "determinate":
                            cubuk.stop()
                            cubuk.configure(mode="determinate")
                        cubuk.configure(maximum=t, value=n - 1)
                    baslik.configure(text=f"{tanim.etiket}  {n}/{t}")
                    alt.configure(text=Path(p).name if islem != "arkaplan" or n > 1
                                  else f"{Path(p).name}  {_('model_yukleniyor')}")
                elif olay == "bitti":
                    bitir(*veri)
                    return
        except queue.Empty:
            pass
        kok.after(100, dongu)

    threading.Thread(target=is_parcacigi, daemon=True).start()
    kok.after(100, dongu)
    kok.mainloop()


# ---------------------------------------------------------------- sağ tık kuyruğu
def kuyruk(islem, yol):
    """Explorer her seçili dosya için ayrı bir işlem başlatır. Hepsini tek pencerede toplar."""
    import msvcrt
    klasor = KUYRUK / islem
    klasor.mkdir(parents=True, exist_ok=True)
    giris = klasor / f"{time.time_ns()}_{os.getpid()}.txt"
    gecici = giris.with_suffix(".tmp")
    gecici.write_text(yol, encoding="utf-8")
    gecici.replace(giris)

    kilit = open(KUYRUK / f"{islem}.lock", "a+")
    while True:
        try:
            kilit.seek(0)
            msvcrt.locking(kilit.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            if not giris.exists():
                return  # başka bir işlem dosyamızı aldı
            time.sleep(0.25)

    def topla():
        bulunan = []
        for f in sorted(klasor.glob("*.txt")):
            try:
                bulunan.append(Path(f.read_text(encoding="utf-8")))
                f.unlink()
            except Exception:
                pass
        return bulunan

    try:
        time.sleep(1.2 if ISLEM[islem].toplu else 0.6)
        dosyalar = topla()
        if dosyalar:
            pencereli_calistir(islem, dosyalar, None if ISLEM[islem].toplu else topla)
    finally:
        kilit.seek(0)
        msvcrt.locking(kilit.fileno(), msvcrt.LK_UNLCK, 1)
        kilit.close()


def main(argv):
    if len(argv) >= 3 and argv[0] == "kuyruk" and argv[1] in ISLEM:
        kuyruk(argv[1], argv[2])
    elif len(argv) >= 3 and argv[0] == "calistir" and argv[1] in ISLEM:
        liste = Path(argv[2])
        dosyalar = [s for s in liste.read_text(encoding="utf-8").splitlines() if s.strip()]
        try:
            liste.unlink()
        except Exception:
            pass
        pencereli_calistir(argv[1], dosyalar)
    elif argv and argv[0] == "model-indir":
        from rembg import new_session
        new_session(ayarlar()["arkaplan_modeli"])
        print(_("model_hazir"))
    elif len(argv) >= 3 and argv[0] == "dene" and argv[1] in ISLEM:  # pencere olmadan (test)
        ayar_ek = None
        if argv[1] in ("pdfsifrele", "pdfsifrekaldir"):
            soru = _("pdf_sifre_sor") if argv[1] == "pdfsifrele" else _("pdf_sifre_gir")
            if sys.stdin.isatty():
                import getpass
                sifre = getpass.getpass(soru + " ")
            else:  # borudan da okunabilsin (otomatik denemeler)
                sifre = sys.stdin.readline().rstrip("\r\n")
            ayar_ek = {"pdf_sifre": sifre}
        tamam, hatalar = isle(argv[1], argv[2:], ayar_ek=ayar_ek)
        for t in tamam:
            print("TAMAM", t)
        for p, h in hatalar:
            print("HATA ", p, "-", h)
        return 1 if hatalar else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
