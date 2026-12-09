# Katkıda bulunma rehberi

> **English speakers:** contributions in English are very welcome too. Issues and pull requests can be written in English; see the [English README](README.en.md).

Dosya Dönüştürücü'ye katkıda bulunmak istediğiniz için teşekkürler! 🎉
Bu rehber, ilk katkınızı olabildiğince kolay yapabilmeniz için yazıldı.

## Katkı yolları

| Ne yapmak istiyorsunuz? | Nasıl? |
|---|---|
| Hata bildirmek | [Issues](https://github.com/serkngdk06/dosya-donusturucu/issues/new/choose) → **Hata bildirimi** |
| Yeni özellik önermek | [Issues](https://github.com/serkngdk06/dosya-donusturucu/issues/new/choose) → **Özellik önerisi** |
| Kod, tema ya da çeviri eklemek | Depoyu fork'layın, bir dal açın, Pull Request gönderin |

Büyük bir değişikliğe başlamadan önce bir issue açıp fikrinizi paylaşmanız, aynı işin iki kez yapılmasını önler.

## Geliştirme ortamı

1. Windows 10/11 ve **Python 3.12** (python.org'dan) kurun.
2. Depoyu klonlayın:
   ```powershell
   git clone https://github.com/serkngdk06/dosya-donusturucu.git
   cd dosya-donusturucu
   ```
3. Programı kendi bilgisayarınıza kurun (geliştirme kopyasından):
   ```powershell
   powershell -ExecutionPolicy Bypass -File kurulum\kur.ps1
   ```
   Kurulum `uygulama\` klasörünü `%USERPROFILE%\.dosya-donusturucu\uygulama` içine kopyalar. Kodda değişiklik yaptıktan sonra komutu tekrar çalıştırarak güncelleyin.
4. Bir dönüşümü menüsüz denemek için:
   ```powershell
   %USERPROFILE%\.dosya-donusturucu\venv\Scripts\python.exe uygulama\donustur.py dene pdfsikistir C:\yol\dosya.pdf
   ```
5. Yuvarlak menüyü bir temayla önizlemek için:
   ```powershell
   %USERPROFILE%\.dosya-donusturucu\venv\Scripts\python.exe uygulama\secim.py kahraman
   ```

## Yeni bir dönüşüm eklemek

Tüm dönüşümler `uygulama/donustur.py` içindedir.

1. `ISLEMLER` listesine bir satır ekleyin:
   ```python
   Islem("anahtar", "Menüde görünen ad", "kısa açıklama", "KATEGORİ", {".uzanti1", ".uzanti2"}),
   ```
   Birden çok dosyadan **tek** çıktı üretiyorsa (PDF birleştirme, ZIP gibi) sonuna `toplu=True` ekleyin.
2. İşi yapan fonksiyonu yazın:
   - tek tek işlenenler için `def yap_anahtar(p: Path, a: dict) -> Path`
   - toplu olanlar için `def yap_anahtar(dosyalar, a, ilerleme) -> Path`

   Çıktıyı **orijinalin yanına** yazın ve adını `benzersiz(...)` ile alın; orijinal dosyayı asla değiştirmeyin. Hata durumunda kullanıcıya gösterilecek **Türkçe** bir `RuntimeError` fırlatın.
3. Fonksiyonu `YAPICILAR` (ya da `TOPLU_YAPICILAR`) sözlüğüne ekleyin.
4. Yeni bir dosya türü eklediyseniz, uzantı kümesini `menu_kayit.py` içindeki `tum = sorted(...)` satırına da ekleyin.
5. Gerekiyorsa `requirements.txt` dosyasına paketi ekleyin.
6. README'deki "Neler yapabilir?" tablosunu güncelleyin.

7. `uygulama/dil.py` içindeki `ISLEM_METIN` sözlüğüne işlemin Türkçe ve İngilizce adını ekleyin; yeni hata mesajlarını da `METIN` sözlüğüne iki dilde yazın ve kodda `_("anahtar")` ile kullanın.

Sağ tık menüsü ve yuvarlak menü yeni işlemi kendiliğinden gösterir.

## Yeni bir dil eklemek

Tüm arayüz metinleri `uygulama/dil.py` dosyasındadır:

1. `DILLER` listesine dil kodunu (ör. `"de"`) ve `DIL_ADLARI`'na adını ekleyin.
2. `METIN`, `ISLEM_METIN` ve `TEMA_METIN` sözlüklerine aynı anahtarlarla yeni bir bölüm ekleyip çevirin. Eksik kalan anahtarlar Türkçe görünür.
3. İsterseniz `sistem_dili()` fonksiyonuna Windows dil kodunu ekleyin; kurulum sihirbazı (`Kurulum.cs`) ve `kur.ps1` / `kaldir.ps1` şimdilik yalnızca Türkçe ve İngilizce bilir.

Yuvarlak menüde **L** tuşu dilleri sırayla değiştirir.

## Yeni bir tema eklemek

Temalar `uygulama/secim.py` içindeki `TANIMLAR` sözlüğündedir. Var olan bir temayı kopyalayıp renkleri, yazı tiplerini ve başlığı değiştirmek en kolay yoldur. İsterseniz `_amblem_...` biçiminde küçük bir çizim fonksiyonu yazıp `AMBLEMLER` sözlüğüne ekleyebilirsiniz.

⚠️ **Telif hakkı:** Temalar yalnızca **özgün çizimlerle** yapılmalıdır. Oyun, dizi, film ya da markaların logolarını, karakter görsellerini veya ekran görüntülerini depoya eklemeyin. Bir yapımın *havasından* esinlenmek sorun değildir; görselini kopyalamak sorundur.

Yeni temanın tüm dilim sayılarında (2'den 7'ye) düzgün göründüğünü önizlemeyle kontrol edin ve PR'a bir ekran görüntüsü ekleyin.

## Kurulum sihirbazını değiştirmek

Sihirbazın kaynağı `kurulum/sihirbaz/Kurulum.cs` dosyasıdır. Windows'ta hazır bulunan .NET Framework derleyicisiyle derlenir:

```powershell
kurulum\sihirbaz\derle.bat
```

Çıktı, depo kökündeki `Kurulum.exe` dosyasıdır. Kaynakta değişiklik yaptıysanız exe'yi de yeniden derleyip PR'a ekleyin. Kurulumun asıl işi `kurulum/kur.ps1` ve `kurulum/kaldir.ps1` betiklerindedir.

## Kod kuralları

- Kullanıcıya görünen metinleri koda doğrudan yazmayın; `dil.py`'ye **Türkçe ve İngilizce** ekleyip `_("anahtar")` ile kullanın. Değişken ve fonksiyon adları projenin geri kalanı gibi Türkçe.
- Yönetici izni gerektiren hiçbir şey eklemeyin; her şey `HKCU` ve kullanıcı klasöründe kalmalı.
- Dosyalar hiçbir zaman internete gönderilmemeli. Bir özellik bulut servisi gerektiriyorsa önce issue açıp tartışalım.
- `kaldir.ps1` eklediğiniz her şeyi geri almalı (kayıt defteri, kısayol, dosya).
- Python kodu için PEP 8'e yakın, satır uzunluğu ~110.

## Pull Request kontrol listesi

- [ ] Değişikliği kendi bilgisayarımda `kur.ps1` ile kurup gerçek dosyalarla denedim
- [ ] Kaldırma (`Kurulum.exe` → Kaldır) eklediğim her şeyi temizliyor
- [ ] README'yi (ve gerekiyorsa ekran görüntülerini) güncelledim
- [ ] Telifli görsel ya da kişisel bilgi eklemedim

## Davranış kuralları

Herkese saygılı ve yapıcı olun. Yeni başlayanların sorularına sabırla yanıt verin. Bu proje öğrenmek ve birlikte üretmek için var.

Teşekkürler! 💛
