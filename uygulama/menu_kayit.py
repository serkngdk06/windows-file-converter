# -*- coding: utf-8 -*-
"""Sağ tık menüsünü, klasik menüyü ve başlangıç kısayolunu kurar / kaldırır.

  python menu_kayit.py kur [--klasik-menu] [--baslangic-yok] [--masaustu] [--baslat-yok] [--dil tr|en]
  python menu_kayit.py dil [tr|en]   (menüyü, kısayolları ve kayıtları yeni dilde yeniden yazar)
  python menu_kayit.py kaldir
"""
import os
import sys
import ctypes
import winreg
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import donustur as D  # noqa: E402
import dil as _dil  # noqa: E402
from donustur import ISLEMLER, RESIM, VIDEO, SES, BELGE, PDF, ARSIV, MOTOR, _  # noqa: E402

UYG = Path(__file__).resolve().parent
PYW = MOTOR / "venv" / "Scripts" / "pythonw.exe"
SIMGE = MOTOR / "simge.ico"
SINIFLAR = r"Software\Classes"
AD = "DosyaDonusturucu"
KLASIK = r"Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}"
KLASIK_ISARET = MOTOR / "klasik_menu_bizden"
BASLANGIC = Path(os.environ["APPDATA"]) / r"Microsoft\Windows\Start Menu\Programs\Startup"
SURUM = "1.0.0"
PROGRAMLAR = Path(os.environ["APPDATA"]) / r"Microsoft\Windows\Start Menu\Programs"


# Kısayol adları etkin dile göre değişir; kaldırırken tüm dillerdeki adlar silinir.
def uygulama_adi(dil=None):
    return _dil.metin(dil or D.DIL, "uygulama")


def baslangic_kisayolu(dil=None):
    return BASLANGIC / f"{uygulama_adi(dil)} (Ctrl+Alt+D).lnk"


def baslat_klasoru(dil=None):
    return PROGRAMLAR / uygulama_adi(dil)
KURULUM_EXE = MOTOR / "kurulum" / "Kurulum.exe"
KALDIRMA = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\DosyaDonusturucu"


def masaustu():
    try:
        import win32com.client
        return Path(win32com.client.Dispatch("WScript.Shell").SpecialFolders("Desktop"))
    except Exception:
        return Path(os.environ["USERPROFILE"]) / "Desktop"


def yaz(yol, degerler):
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, yol, 0, winreg.KEY_WRITE) as k:
        for ad, deger in degerler.items():
            winreg.SetValueEx(k, ad, 0, winreg.REG_SZ, deger)


def sil_agac(yol):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, yol, 0,
                            winreg.KEY_READ | winreg.KEY_WRITE) as k:
            while True:
                try:
                    alt = winreg.EnumKey(k, 0)
                except OSError:
                    break
                sil_agac(yol + "\\" + alt)
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, yol)
    except FileNotFoundError:
        pass


def degisti_bildir():
    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)


BOYUTLAR = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)]


def logo_kare(kaynak, B=256):
    """logo.png'deki amblemi bulur, kenarı yuvarlatılmış kare bir simge yapar."""
    from PIL import Image, ImageDraw, ImageOps
    im = Image.open(kaynak).convert("RGB")
    gri = ImageOps.grayscale(im)
    kutu = gri.point(lambda v: 255 if v < 90 else 0).getbbox() or (0, 0, *im.size)
    zemin = im.getpixel((2, 2))
    cx, cy = (kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2
    yari = max(kutu[2] - kutu[0], kutu[3] - kutu[1]) / 2 * 1.16
    tuval = Image.new("RGB", (int(yari * 2), int(yari * 2)), zemin)
    tuval.paste(im, (int(yari - cx), int(yari - cy)))
    buyuk = tuval.resize((B * 4, B * 4), Image.LANCZOS)
    maske = Image.new("L", buyuk.size, 0)
    ImageDraw.Draw(maske).rounded_rectangle((0, 0, B * 4 - 1, B * 4 - 1), B * 4 // 5, fill=255)
    buyuk.putalpha(maske)
    return buyuk.resize((B, B), Image.LANCZOS)


def logo_ico(kaynak, hedef):
    logo_kare(kaynak).save(hedef, sizes=BOYUTLAR)


def simge_uret():
    logo = MOTOR / "logo.png"
    if logo.exists():
        try:
            logo_ico(logo, SIMGE)
            return
        except Exception:
            pass
    from PIL import Image, ImageDraw
    B = 256
    im = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(B):  # dikey renk geçişi
        t = y / B
        d.line([(0, y), (B, y)], fill=(int(91 + 40 * t), int(92 - 30 * t), int(240 - 20 * t), 255))
    maske = Image.new("L", (B, B), 0)
    ImageDraw.Draw(maske).rounded_rectangle((8, 8, B - 8, B - 8), 52, fill=255)
    im.putalpha(maske)
    d = ImageDraw.Draw(im)
    beyaz = (255, 255, 255, 255)
    d.rectangle((60, 82, 170, 106), fill=beyaz)
    d.polygon([(166, 56), (210, 94), (166, 132)], fill=beyaz)
    d.rectangle((86, 150, 196, 174), fill=beyaz)
    d.polygon([(90, 124), (46, 162), (90, 200)], fill=beyaz)
    im.save(SIMGE, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


def menu_kur():
    if not SIMGE.exists():
        simge_uret()
    surucu = UYG / "donustur.py"
    tum = sorted(RESIM | VIDEO | SES | BELGE | PDF | ARSIV)
    for uz in tum:
        islemler = [i for i in ISLEMLER if uz in i.uzantilar]
        grup = f"{AD}." + "-".join(i.anahtar for i in islemler)
        yaz(rf"{SINIFLAR}\SystemFileAssociations\{uz}\shell\{AD}", {
            "MUIVerb": _("menu_fiil"),
            "Icon": str(SIMGE),
            "ExtendedSubCommandsKey": grup,
            "MultiSelectModel": "Player",
        })
        for n, isl in enumerate(islemler, 1):
            yol = rf"{SINIFLAR}\{grup}\shell\{n:02d}_{isl.anahtar}"
            yaz(yol, {"MUIVerb": isl.etiket, "MultiSelectModel": "Player"})
            yaz(yol + r"\command", {"": f'"{PYW}" "{surucu}" kuyruk {isl.anahtar} "%1"'})
    degisti_bildir()
    print(_("menu_eklendi", n=len(tum)))


def menu_kaldir():
    for uz in sorted(RESIM | VIDEO | SES | BELGE | PDF | ARSIV):
        sil_agac(rf"{SINIFLAR}\SystemFileAssociations\{uz}\shell\{AD}")
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, SINIFLAR) as k:
        adlar, i = [], 0
        while True:
            try:
                adlar.append(winreg.EnumKey(k, i))
                i += 1
            except OSError:
                break
    for ad in adlar:
        if ad.startswith(AD + "."):
            sil_agac(rf"{SINIFLAR}\{ad}")
    degisti_bildir()
    print(_("menu_kaldirildi"))


def klasik_menu_ac():
    try:
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, KLASIK + r"\InprocServer32").Close()
        print(_("klasik_zaten"))
        return
    except FileNotFoundError:
        pass
    yaz(KLASIK + r"\InprocServer32", {"": ""})
    KLASIK_ISARET.write_text("1", encoding="utf-8")
    print(_("klasik_acildi"))


def klasik_menu_kapat():
    if KLASIK_ISARET.exists():  # sadece biz açtıysak geri al
        sil_agac(KLASIK)
        KLASIK_ISARET.unlink()
        print(_("klasik_kapandi"))


def baslangic_kur():
    import win32com.client
    BASLANGIC.mkdir(parents=True, exist_ok=True)
    baslangic_kaldir()
    k = win32com.client.Dispatch("WScript.Shell").CreateShortcut(str(baslangic_kisayolu()))
    k.TargetPath = str(PYW)
    k.Arguments = f'"{UYG / "kisayol.pyw"}"'
    k.WorkingDirectory = str(UYG)
    k.IconLocation = str(SIMGE)
    k.Description = _("tus_aciklama")
    k.Save()
    print(_("baslangic_eklendi"))


def baslangic_var():
    return any(baslangic_kisayolu(d).exists() for d in _dil.DILLER)


def baslangic_kaldir():
    for d in _dil.DILLER:
        baslangic_kisayolu(d).unlink(missing_ok=True)


def _kisayol(yol, hedef, argumanlar="", aciklama="", calisma=None):
    import win32com.client
    yol.parent.mkdir(parents=True, exist_ok=True)
    k = win32com.client.Dispatch("WScript.Shell").CreateShortcut(str(yol))
    k.TargetPath = str(hedef)
    k.Arguments = argumanlar
    k.WorkingDirectory = str(calisma or UYG)
    k.IconLocation = str(SIMGE)
    k.Description = aciklama
    k.Save()


def kisayollar_kur(masaustune=False, baslat=True):
    """Kısayola tıklayınca dosya seçtirir; dosyaları kısayolun üstüne bırakmak da çalışır."""
    hedef, arg = PYW, f'"{UYG / "kisayol.pyw"}" --sec'
    aciklama = _("kisayol_aciklama")
    if baslat:
        _kisayol(baslat_klasoru() / f"{uygulama_adi()}.lnk", hedef, arg, aciklama)
        if KURULUM_EXE.exists():
            _kisayol(baslat_klasoru() / f"{_('kaldir_kisayol')}.lnk", KURULUM_EXE, "/kaldir",
                     _("kaldir_aciklama"), KURULUM_EXE.parent)
        print(_("baslat_eklendi"))
    if masaustune:
        _kisayol(masaustu() / f"{uygulama_adi()}.lnk", hedef, arg, aciklama)
        print(_("masaustu_eklendi"))


def _masaustleri():
    return {masaustu(), Path(os.environ["USERPROFILE"]) / "Desktop"}


def kisayol_durumu():
    """(masaüstünde var mı, Başlat menüsünde var mı)"""
    masa = any((m / f"{uygulama_adi(d)}.lnk").exists() for m in _masaustleri() for d in _dil.DILLER)
    baslat = any(baslat_klasoru(d).exists() for d in _dil.DILLER)
    return masa, baslat


def kisayollar_kaldir():
    import shutil
    for d in _dil.DILLER:
        shutil.rmtree(baslat_klasoru(d), ignore_errors=True)
        for yer in _masaustleri():
            (yer / f"{uygulama_adi(d)}.lnk").unlink(missing_ok=True)


def _klasor_boyutu_kb(yol):
    return sum(f.stat().st_size for f in Path(yol).rglob("*") if f.is_file()) // 1024


def uygulamalar_kaydi():
    """Ayarlar > Uygulamalar listesinde görünsün ve oradan kaldırılabilsin."""
    import datetime
    kaldir = f'"{KURULUM_EXE}" /kaldir'
    yaz(KALDIRMA, {
        "DisplayName": uygulama_adi(),
        "DisplayVersion": SURUM,
        "Publisher": "Serkan Gedik",
        "DisplayIcon": str(SIMGE),
        "InstallLocation": str(MOTOR),
        "UninstallString": kaldir,
        "QuietUninstallString": kaldir + " /sessiz",
        "Comments": _("uygulama_aciklama"),
        "InstallDate": datetime.date.today().strftime("%Y%m%d"),
    })
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, KALDIRMA, 0, winreg.KEY_WRITE) as k:
        for ad, deger in (("NoModify", 1), ("NoRepair", 1),
                          ("EstimatedSize", min(_klasor_boyutu_kb(MOTOR), 0x7FFFFFFF))):
            winreg.SetValueEx(k, ad, 0, winreg.REG_DWORD, deger)


def dil_ayarla(kod):
    a = D.ayarlar()
    if kod in _dil.DILLER:
        a["dil"] = kod
        D.ayar_kaydet(a)
    D.ayarlar()  # D.DIL güncellenir


def dil_yenile():
    """Dil değişince: menü yazıları, kısayol adları ve Uygulamalar kaydı yeni dilde."""
    menu_kur()
    if baslangic_var():
        baslangic_kur()
    masa, baslat = kisayol_durumu()
    kisayollar_kaldir()
    kisayollar_kur(masa, baslat)
    try:
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, KALDIRMA).Close()
        uygulamalar_kaydi()
    except FileNotFoundError:
        pass


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if "--dil" in sys.argv[:-1]:
        dil_ayarla(sys.argv[sys.argv.index("--dil") + 1])
    else:
        D.ayarlar()
    if komut == "dil":
        if len(sys.argv) > 2 and sys.argv[2] in _dil.DILLER:
            dil_ayarla(sys.argv[2])
        dil_yenile()
    elif komut == "kur":
        simge_uret()
        menu_kur()
        if "--klasik-menu" in sys.argv:
            klasik_menu_ac()
        if "--baslangic-yok" in sys.argv:
            baslangic_kaldir()
        else:
            baslangic_kur()
        kisayollar_kaldir()
        kisayollar_kur("--masaustu" in sys.argv, "--baslat-yok" not in sys.argv)
        uygulamalar_kaydi()
    elif komut == "kaldir":
        menu_kaldir()
        klasik_menu_kapat()
        baslangic_kaldir()
        kisayollar_kaldir()
        sil_agac(KALDIRMA)
    else:
        print(__doc__)
        sys.exit(2)
