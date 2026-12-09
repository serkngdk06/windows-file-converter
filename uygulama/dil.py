# -*- coding: utf-8 -*-
"""Arayüz metinleri (Türkçe / English).

Yeni bir dil eklemek için METIN sözlüğüne aynı anahtarlarla yeni bir bölüm ekleyin
ve DILLER listesine kodunu yazın. Eksik anahtarlar Türkçeye geri düşer.
"""
import ctypes

DILLER = ["tr", "en"]
DIL_ADLARI = {"tr": "Türkçe", "en": "English"}


def sistem_dili():
    """Windows arayüz dili Türkçeyse 'tr', değilse 'en'."""
    try:
        return "tr" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x1F else "en"
    except Exception:
        return "tr"


# İşlem adları: anahtar -> (menüde görünen ad, kısa açıklama)
ISLEM_METIN = {
    "tr": {
        "jpg": ("JPG'ye çevir", ".jpg"),
        "png": ("PNG'ye çevir", ".png"),
        "arkaplan": ("Arka planı sil", "şeffaf .png"),
        "kucult": ("Küçült / sıkıştır", "{px} px"),
        "pdf": ("PDF yap", "tek .pdf"),
        "exif": ("Konum / EXIF sil", "gizlilik"),
        "mp3": ("Sesi MP3 yap", ".mp3"),
        "gif": ("GIF'e çevir", ".gif"),
        "mp4": ("MP4'e çevir", ".mp4"),
        "belgepdf": ("PDF'e çevir", ".pdf"),
        "pdfword": ("Word'e çevir", ".docx"),
        "pdfjpg": ("Sayfaları JPG yap", ".jpg"),
        "pdfsikistir": ("PDF'i sıkıştır", "küçük .pdf"),
        "pdfbirlestir": ("PDF'leri birleştir", "tek .pdf"),
        "pdfsifrele": ("PDF'e şifre koy", "şifreli .pdf"),
        "pdfsifrekaldir": ("PDF şifresini kaldır", "şifresiz .pdf"),
        "zip": ("ZIP yap", "tek .zip"),
        "zipac": ("ZIP'i aç", "klasöre"),
    },
    "en": {
        "jpg": ("Convert to JPG", ".jpg"),
        "png": ("Convert to PNG", ".png"),
        "arkaplan": ("Remove background", "transparent .png"),
        "kucult": ("Resize / compress", "{px} px"),
        "pdf": ("Make PDF", "one .pdf"),
        "exif": ("Remove location / EXIF", "privacy"),
        "mp3": ("Extract audio as MP3", ".mp3"),
        "gif": ("Convert to GIF", ".gif"),
        "mp4": ("Convert to MP4", ".mp4"),
        "belgepdf": ("Convert to PDF", ".pdf"),
        "pdfword": ("Convert to Word", ".docx"),
        "pdfjpg": ("Pages to JPG", ".jpg"),
        "pdfsikistir": ("Compress PDF", "smaller .pdf"),
        "pdfbirlestir": ("Merge PDFs", "one .pdf"),
        "pdfsifrele": ("Protect PDF", "with password"),
        "pdfsifrekaldir": ("Remove PDF password", "unlocked copy"),
        "zip": ("Make ZIP", "one .zip"),
        "zipac": ("Extract ZIP", "to folder"),
    },
}

# Yuvarlak menünün ortasındaki başlık ve alt yazı: tema -> (başlık, alt yazı; {n} = dosya sayısı)
TEMA_METIN = {
    "en": {
        "taktik": ("CONVERT", "$ {n} FILES"),
        "ajan": ("PROTOCOL", "{n} files selected"),
        "blok": ("CRAFT", "{n} files ready!"),
        "arcade": ("CONVERT!", "CREDIT {n:02d}"),
        "efsane": ("ARENA", "{n} files"),
        "radyal": ("Convert", "{n} files"),
        "lab": ("Convert", "{n} files"),
        "soygun": ("PLAN", "{n} files"),
        "vadi": ("VALLEY", "{n} files"),
        "hamle": ("Gambit", "{n} files"),
        "kure": ("BATTLE!", "{n} files"),
        "orumcek": ("THWIP!", "{n} files"),
        "kahraman": ("BAM!", "{n} FILES"),
        "gece": ("What now?", "{n} files"),
        "sade": ("Convert", "{n} files"),
        "retro": ("C:\\>_", "{n} FILES"),
    },
}

METIN = {
    "tr": {
        "uygulama": "Dosya Dönüştürücü",
        "menu_fiil": "Dönüştür",
        "hazirlaniyor": "Hazırlanıyor…",
        "model_yukleniyor": "(ilk seferde model yükleniyor)",
        "n_hazir": "✓ {n} dosya hazır",
        "kaydedildi": "Kaydedildi: {yer}",
        "tamam_hata": "{n} tamam, {h} hata",
        "kapat": "Kapat",
        "klasoru_ac": "Klasörü aç",
        "ayrintilar": "Ayrıntılar",
        "dosya_yok": "Dosya bulunamadı.",
        "uygulanmaz": "Bu işlem {uz} dosyalarına uygulanmaz.",
        "ses_yok": "Bu dosyada ses yok.",
        "ffmpeg_kod": "ffmpeg hata kodu {kod}",
        "office_yok": "Microsoft {ad} bulunamadı; bu dönüşüm için Office gerekli.",
        "office_acamadi": "Office dosyayı açamadı (dosya bozuk, şifreli ya da başka bir programda açık olabilir).",
        "pdf_sifreli": "PDF şifreli.",
        "pdf_sifre_sor": "PDF için bir şifre girin:",
        "pdf_sifre_gir": "PDF'in şifresini girin:",
        "pdf_sifre_gerekli": "Şifre boş olamaz.",
        "pdf_sifre_yanlis": "Şifre yanlış.",
        "pdf_sifresiz": "Bu PDF şifreli değil.",
        "pdf_zaten_kucuk": "Bu PDF zaten sıkıştırılmış, daha fazla küçülmedi.",
        "zip_sifreli": "ZIP şifreli; Windows Gezgini ya da 7-Zip ile açın.",
        "zip_guvensiz": "ZIP güvenli değil: {ad}",
        "once_sec": "Önce Gezgin'de bir veya birkaç dosya seçin.",
        "uygun_yok": "Seçili dosyalar için uygun bir işlem yok.",
        "tus_mesgul": "Ctrl+Alt+D başka bir program tarafından kullanılıyor.",
        "dosya_secin": "Dosya Dönüştürücü - dosya seçin",
        "dil_degisti": "Dil: Türkçe",
        "kisayol_aciklama": "Dosya seçin, yuvarlak menüden dönüşümü seçin",
        "kaldir_kisayol": "Dosya Dönüştürücü'yü kaldır",
        "kaldir_aciklama": "Programı bilgisayardan kaldırır",
        "tus_aciklama": "Dosya Dönüştürücü kısayol tuşu (Ctrl+Alt+D)",
        "uygulama_aciklama": "Sağ tık ve Ctrl+Alt+D ile dosya dönüştürme",
        "model_hazir": "Arka plan modeli hazır.",
        "menu_eklendi": "Sağ tık menüsü {n} dosya türüne eklendi.",
        "menu_kaldirildi": "Sağ tık menüsü kaldırıldı.",
        "klasik_zaten": "Klasik sağ tık menüsü zaten açık.",
        "klasik_acildi": "Klasik (tam) sağ tık menüsü açıldı.",
        "klasik_kapandi": "Windows 11 sağ tık menüsü eski haline döndü.",
        "baslangic_eklendi": "Ctrl+Alt+D, Windows açılışında otomatik başlayacak.",
        "baslat_eklendi": "Başlat menüsüne eklendi.",
        "masaustu_eklendi": "Masaüstüne kısayol eklendi.",
    },
    "en": {
        "uygulama": "File Converter",
        "menu_fiil": "Convert",
        "hazirlaniyor": "Preparing…",
        "model_yukleniyor": "(loading the model the first time)",
        "n_hazir": "✓ {n} file(s) ready",
        "kaydedildi": "Saved to: {yer}",
        "tamam_hata": "{n} done, {h} failed",
        "kapat": "Close",
        "klasoru_ac": "Open folder",
        "ayrintilar": "Details",
        "dosya_yok": "File not found.",
        "uygulanmaz": "This action does not apply to {uz} files.",
        "ses_yok": "This file has no audio.",
        "ffmpeg_kod": "ffmpeg error code {kod}",
        "office_yok": "Microsoft {ad} was not found; Office is required for this conversion.",
        "office_acamadi": "Office could not open the file (it may be damaged, password-protected or open in another program).",
        "pdf_sifreli": "The PDF is password-protected.",
        "pdf_sifre_sor": "Enter a password for the PDF:",
        "pdf_sifre_gir": "Enter the PDF password:",
        "pdf_sifre_gerekli": "The password cannot be empty.",
        "pdf_sifre_yanlis": "Wrong password.",
        "pdf_sifresiz": "This PDF is not password-protected.",
        "pdf_zaten_kucuk": "This PDF is already compressed and could not be made smaller.",
        "zip_sifreli": "The ZIP is password-protected; open it with File Explorer or 7-Zip.",
        "zip_guvensiz": "Unsafe ZIP entry: {ad}",
        "once_sec": "Select one or more files in File Explorer first.",
        "uygun_yok": "No available action for the selected files.",
        "tus_mesgul": "Ctrl+Alt+D is already used by another program.",
        "dosya_secin": "File Converter - choose files",
        "dil_degisti": "Language: English",
        "kisayol_aciklama": "Choose files, then pick a conversion from the round menu",
        "kaldir_kisayol": "Uninstall File Converter",
        "kaldir_aciklama": "Removes the program from this computer",
        "tus_aciklama": "File Converter hotkey (Ctrl+Alt+D)",
        "uygulama_aciklama": "Convert files from the right-click menu and Ctrl+Alt+D",
        "model_hazir": "Background removal model is ready.",
        "menu_eklendi": "Right-click menu added to {n} file types.",
        "menu_kaldirildi": "Right-click menu removed.",
        "klasik_zaten": "Classic right-click menu is already on.",
        "klasik_acildi": "Classic (full) right-click menu turned on.",
        "klasik_kapandi": "Windows 11 right-click menu restored.",
        "baslangic_eklendi": "Ctrl+Alt+D will start automatically with Windows.",
        "baslat_eklendi": "Added to the Start menu.",
        "masaustu_eklendi": "Desktop shortcut added.",
    },
}


def metin(dil, anahtar, **kw):
    s = METIN.get(dil, {}).get(anahtar) or METIN["tr"][anahtar]
    return s.format(**kw) if kw else s


def islem_metni(dil, anahtar):
    return ISLEM_METIN.get(dil, {}).get(anahtar) or ISLEM_METIN["tr"][anahtar]
