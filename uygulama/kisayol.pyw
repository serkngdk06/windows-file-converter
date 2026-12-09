# -*- coding: utf-8 -*-
"""Arka planda Ctrl+Alt+D tuşunu dinler; Gezgin'de seçili dosyalar için seçim ekranını açar.

  pythonw kisayol.pyw              -> kısayol tuşu dinleyicisi (Windows açılışında başlar)
  pythonw kisayol.pyw --sec [dosya] -> masaüstü/Başlat kısayolu: dosya seçtirir, menüyü açar
"""
import os
import sys
import time
import queue
import struct
import ctypes
import tempfile
import threading
import subprocess
import tkinter as tk
from ctypes import wintypes
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import donustur  # noqa: E402
import dil  # noqa: E402
import secim  # noqa: E402
from secim import Secici  # noqa: E402

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
try:  # yüksek çözünürlüklü ekranlarda bulanık olmasın
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass
MOD_ALT, MOD_CONTROL, MOD_NOREPEAT = 0x1, 0x2, 0x4000
WM_HOTKEY = 0x0312
GEZGIN_SINIFLARI = {"CabinetWClass", "ExploreWClass", "Progman", "WorkerW"}

SECIM_MODU = len(sys.argv) > 1 and sys.argv[1] == "--sec"
SIMGE = donustur.MOTOR / "simge.ico"

if not SECIM_MODU:  # dinleyiciden tek kopya çalışsın
    _mutex = kernel32.CreateMutexW(None, False, "DosyaDonusturucu_Kisayol")
    if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        sys.exit(0)

olaylar = queue.Queue()


def dinle():
    if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, ord("D")):
        olaylar.put("kayit_hatasi")
        return
    msg = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        if msg.message == WM_HOTKEY:
            olaylar.put("tus")


def on_plandaki_sinif():
    hwnd = user32.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


# ------------------------------------------------------------ pano üzerinden seçimi alma
def _hdrop(yollar):
    veri = ("\0".join(yollar) + "\0\0").encode("utf-16-le")
    return struct.pack("<IiiII", 20, 0, 0, 0, 1) + veri


def pano_yedekle(wc):
    yedek = {}
    for bicim in (wc.CF_UNICODETEXT, wc.CF_HDROP, wc.CF_DIB):
        try:
            if wc.IsClipboardFormatAvailable(bicim):
                yedek[bicim] = wc.GetClipboardData(bicim)
        except Exception:
            pass
    return yedek


def pano_geri_yukle(wc, yedek):
    wc.EmptyClipboard()
    for bicim, veri in yedek.items():
        try:
            if bicim == wc.CF_HDROP:
                veri = _hdrop(list(veri))
            wc.SetClipboardData(bicim, veri)
        except Exception:
            pass


def pano_ac(wc):
    for _ in range(20):
        try:
            wc.OpenClipboard()
            return True
        except Exception:
            time.sleep(0.03)
    return False


def secili_dosyalar():
    import win32clipboard as wc
    # Kullanıcı Ctrl/Alt/D tuşlarını bırakana kadar bekle (yoksa Ctrl+Alt+C gider)
    for _ in range(60):
        if not any(user32.GetAsyncKeyState(k) & 0x8000 for k in (0x10, 0x11, 0x12, 0x44)):
            break
        time.sleep(0.02)
    if not pano_ac(wc):
        return []
    try:
        yedek = pano_yedekle(wc)
        wc.EmptyClipboard()
    finally:
        wc.CloseClipboard()

    for vk, bayrak in ((0x11, 0), (0x43, 0), (0x43, 2), (0x11, 2)):  # Ctrl+C
        user32.keybd_event(vk, 0, bayrak, 0)

    dosyalar = []
    for _ in range(40):
        time.sleep(0.03)
        if not pano_ac(wc):
            continue
        try:
            if wc.IsClipboardFormatAvailable(wc.CF_HDROP):
                dosyalar = list(wc.GetClipboardData(wc.CF_HDROP))
        except Exception:
            pass
        finally:
            wc.CloseClipboard()
        if dosyalar:
            break

    if pano_ac(wc):
        try:
            pano_geri_yukle(wc, yedek)
        finally:
            wc.CloseClipboard()
    return [d for d in dosyalar if os.path.isfile(d)]


# ------------------------------------------------------------ arayüz
kok = tk.Tk()
kok.withdraw()
acik = {"secici": None}


def bildirim(yazi):
    t = tk.Toplevel(kok)
    t.overrideredirect(True)
    t.attributes("-topmost", True)
    t.attributes("-alpha", 0.94)
    t.configure(bg="#1c1f24")
    tk.Label(t, text=yazi, bg="#1c1f24", fg="#ffffff", font=("Segoe UI", 10),
             padx=18, pady=12).pack()
    t.update_idletasks()
    t.geometry(f"+{t.winfo_screenwidth() - t.winfo_reqwidth() - 30}"
               f"+{t.winfo_screenheight() - t.winfo_reqheight() - 90}")
    t.after(2500, t.destroy)


def islemi_baslat(islem, dosyalar):
    fd, liste = tempfile.mkstemp(prefix="donustur_", suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join(str(d) for d in dosyalar))
    pyw = Path(sys.executable).with_name("pythonw.exe")
    subprocess.Popen([str(pyw), str(Path(donustur.__file__)), "calistir", islem, liste])


def dil_guncelle():
    donustur.ayarlar()
    secim.DIL = donustur.DIL


def dil_degistir():
    """Yuvarlak menüde L: Türkçe <-> English. Sağ tık menüsü de yeni dilde yeniden yazılır."""
    a = donustur.ayarlar()
    diller = dil.DILLER
    a["dil"] = diller[(diller.index(a["dil"]) + 1) % len(diller)]
    donustur.ayar_kaydet(a)
    dil_guncelle()
    pyw = Path(sys.executable).with_name("pythonw.exe")
    subprocess.Popen([str(pyw), str(Path(donustur.__file__).with_name("menu_kayit.py")), "dil"])
    bildirim(donustur._("dil_degisti"))


def tema_kaydet(tema):
    a = donustur.ayarlar()
    a["tema"] = tema
    donustur.ayar_kaydet(a)


def tus_basildi():
    if acik["secici"] is not None:
        return
    if on_plandaki_sinif() not in GEZGIN_SINIFLARI:
        return
    dil_guncelle()  # dil başka yerden değişmiş olabilir
    dosyalar = secili_dosyalar()
    if not dosyalar:
        bildirim(donustur._("once_sec"))
        return
    islemler = donustur.uygun_islemler(dosyalar)
    if not islemler:
        bildirim(donustur._("uygun_yok"))
        return
    a = donustur.ayarlar()
    secim.DIL = donustur.DIL

    def kapandi():
        acik["secici"] = None

    acik["secici"] = Secici(kok, dosyalar, islemler, a.get("tema", "taktik"),
                            islemi_baslat, tema_kaydet, kapandi, dil_degistir)


def kontrol():
    try:
        while True:
            olay = olaylar.get_nowait()
            if olay == "tus":
                try:
                    tus_basildi()
                except Exception:
                    donustur.gunluge_yaz("kisayol", "-")
            elif olay == "kayit_hatasi":
                bildirim(donustur._("tus_mesgul"))
    except queue.Empty:
        pass
    kok.after(60, kontrol)


def secim_modu():
    """Kısayola tıklanınca: dosya seçtir (ya da üstüne bırakılanları al), yuvarlak menüyü aç."""
    from tkinter import filedialog
    try:
        kok.iconbitmap(str(SIMGE))
    except Exception:
        pass
    dil_guncelle()
    dosyalar = [d for d in sys.argv[2:] if os.path.isfile(d)]
    if not dosyalar:
        kok.attributes("-topmost", True)
        dosyalar = list(filedialog.askopenfilenames(parent=kok, title=donustur._("dosya_secin")))
    islemler = donustur.uygun_islemler(dosyalar) if dosyalar else []
    if not islemler:
        if dosyalar:
            from tkinter import messagebox
            messagebox.showinfo(donustur._("uygulama"), donustur._("uygun_yok"), parent=kok)
        kok.destroy()
        return
    Secici(kok, dosyalar, islemler, donustur.ayarlar().get("tema", "taktik"), islemi_baslat, tema_kaydet,
           kok.destroy, dil_degistir)


dil_guncelle()
if SECIM_MODU:
    kok.after(10, secim_modu)
else:
    threading.Thread(target=dinle, daemon=True).start()
    kok.after(60, kontrol)
kok.mainloop()
