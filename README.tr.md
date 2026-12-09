<p align="center">
  <img src="logo.png" width="128" alt="Dosya Dönüştürücü logosu">
</p>

<p align="center"><a href="README.md">English</a> · <b>Türkçe</b></p>

<h1 align="center">Dosya Dönüştürücü</h1>

<p align="center">
  Windows için açık kaynak, ücretsiz dosya dönüştürme aracı. Türkçe ve İngilizce arayüz.<br>
  Dosyaya <b>sağ tıklayın → Dönüştür</b> ya da dosyaları seçip <b>Ctrl + Alt + D</b>'ye basın.<br>
  Her şey bilgisayarınızda çalışır; dosyalarınız hiçbir yere gönderilmez.
</p>

<p align="center">
  <a href="https://github.com/serkngdk06/windows-file-converter/releases/latest"><b>⬇ İndir</b></a> ·
  <a href="#neler-yapabilir">Özellikler</a> ·
  <a href="#kurulum">Kurulum</a> ·
  <a href="#kullanım">Kullanım</a> ·
  <a href="#katkıda-bulunun">Katkıda bulunun</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6" alt="Windows 10 | 11">
  <img src="https://img.shields.io/badge/python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/lisans-MIT-green" alt="MIT lisansı">
  <img src="https://img.shields.io/badge/katk%C4%B1lar-a%C3%A7%C4%B1k-brightgreen" alt="Katkılara açık">
</p>

---

<p align="center">
  <img src="docs/ekran/demo.gif" width="720" alt="Tanıtım: dosyaları seçin, Ctrl+Alt+D, yuvarlak menüden işlem seçin, tema ve dil değiştirin">
</p>

## Bu proje nedir?

Dosya Dönüştürücü, günlük hayatta en sık ihtiyaç duyulan dosya işlemlerini tek bir yere toplayan **açık kaynaklı bir Windows aracıdır**: iPhone fotoğrafını JPG yapmak, videodan sesi almak, fotoğrafın arka planını silmek, Word'ü PDF'e çevirmek, büyük bir PDF'i küçültmek, dosyaları ZIP'lemek…

Bunun için bir web sitesine dosya yüklemeniz ya da ayrı ayrı programlar açmanız gerekmez. Dosyaya sağ tıklamanız yeterli. Arka plan silme bile yapay zekâ modeliyle **tamamen bilgisayarınızda** çalışır.

Proje **geliştirilmeye açıktır**. Yeni bir dönüşüm, yeni bir tema, hata düzeltmesi, çeviri ya da sadece bir fikir… Her türlü katkıyı memnuniyetle karşılıyoruz. Nasıl katkıda bulunacağınızı [aşağıda](#katkıda-bulunun) ve [CONTRIBUTING.tr.md](CONTRIBUTING.tr.md) dosyasında bulabilirsiniz.

## Neler yapabilir?

| İşlem | Hangi dosyalarda | Sonuç |
|---|---|---|
| **JPG'ye çevir** | PNG, WEBP, HEIC (iPhone), BMP, TIFF, GIF ve kamera RAW (CR2, CR3, NEF, ARW, DNG, ORF, RW2, RAF…) | `isim.jpg` |
| **PNG'ye çevir** | Tüm resimler (JPG dahil) | `isim.png` |
| **Arka planı sil** | Tüm resimler | `isim_arkaplansiz.png` (şeffaf) |
| **Küçült / sıkıştır** | Tüm resimler | `isim_kucuk.jpg` (uzun kenar 1920 px) |
| **PDF yap** | Tüm resimler (birden fazla seçerseniz hepsi tek PDF olur, ada göre sıralı) | `Birlesik.pdf` |
| **Konum / EXIF sil** | JPG, PNG, WEBP, HEIC… | `isim_temiz.jpg` (konum, kamera, tarih bilgisi silinir) |
| **Sesi MP3 yap** | Video (MP4, MOV, MKV, AVI, WEBM…) ve ses (WAV, M4A, OGG, FLAC, AAC, WMA, OPUS…) | `isim.mp3` |
| **GIF'e çevir** | Videolar | `isim.gif` (480 px genişlik, 12 kare/sn) |
| **MP4'e çevir** | MOV, MKV, AVI, WMV, WEBM… | `isim.mp4` (her yerde açılan H.264) |
| **PDF'e çevir** | Word (DOC, DOCX, RTF, ODT, TXT), Excel (XLS, XLSX, CSV, ODS), PowerPoint (PPT, PPTX, ODP) | `isim.pdf` (bilgisayardaki Office kullanılır) |
| **Word'e çevir** | PDF | `isim.docx` |
| **Sayfaları JPG yap** | PDF | tek sayfa: `isim.jpg`, çok sayfa: `isim_sayfalar\` klasörü |
| **PDF'i sıkıştır** | PDF (özellikle taranmış ya da fotoğraflı belgeler) | `isim_kucuk.pdf` (resimler 120 dpi'ye indirilir, yazılar aynen kalır) |
| **PDF'leri birleştir** | Birden fazla PDF (ada göre sıralı) | `Birlesik.pdf` |
| **PDF'e şifre koy** | PDF | `isim_sifreli.pdf` (şifre sorulur, açmak için gerekir) |
| **PDF şifresini kaldır** | PDF | `isim_sifresiz.pdf` (şifre sorulur, korumasız kopya kaydedilir) |
| **ZIP yap** | Desteklenen tüm dosyalar (birden fazla seçerseniz hepsi tek ZIP olur) | tek dosya: `isim.zip`, çok dosya: `KlasörAdı.zip` |
| **ZIP'i aç** | ZIP | `isim\` klasörü |

- Çıktılar **orijinal dosyanın yanına** kaydedilir. Orijinal dosyaya dokunulmaz. Aynı adda dosya varsa `isim (1).jpg` gibi yeni bir ad verilir.
- Birden fazla dosya seçtiğinizde hepsi tek pencerede, sırayla işlenir.
- Fotoğrafların yönü (EXIF döndürme) korunur, Türkçe karakterli dosya adları sorunsuz çalışır.
- Arayüz **Türkçe** ve **İngilizce**dir; [dil nasıl değiştirilir](#dil--language).

**Örnek:** Dört taranmış PDF'i seçip *PDF'i sıkıştır* dediğinizde sağ altta küçük bir pencere ilerlemeyi gösterir; bitince "Klasörü aç" ile sonuca gidersiniz. Denemelerimizde 9,7 MB'lık taranmış bir A4 sayfası 0,8 MB'a indi.

<p align="center">
  <img src="docs/ekran/ilerleme.png" width="460" alt="İlerleme penceresi: işlem sırasında ve bittiğinde">
</p>

## Kurulum

### Gereksinimler
- **Windows 10** (1809 ve sonrası) ya da **Windows 11**. Yönetici izni gerekmez.
- İlk kurulum için internet bağlantısı ve yaklaşık **1,2 GB** boş alan.
- Python **gerekmez**: bilgisayarda yoksa kurulum Python 3.12'yi yalnızca sizin kullanıcınız için kendisi kurar (winget ile).
- Word / Excel / PowerPoint → PDF dönüşümü için Microsoft Office. Diğer tüm işlemler Office olmadan çalışır.

### Adımlar
1. [**Releases**](https://github.com/serkngdk06/windows-file-converter/releases/latest) sayfasından `windows-file-converter-x.y.z.zip` dosyasını indirin (ya da bu sayfada **Code → Download ZIP**).
2. ZIP'e sağ tıklayıp **Tümünü ayıkla** deyin. Klasörü kalıcı bir yere koyun (ör. Belgeler ya da Masaüstü); tema resimleriniz bu klasörde durur.
3. Klasördeki **`Kurulum.exe`**'ye çift tıklayın.

> **"Windows bilgisayarınızı korudu" uyarısı:** **Ek bilgi → Yine de çalıştır**'a basın. Kurulum programı dijital olarak imzalı olmadığı için bu uyarı çıkar. Kaynak kodu [`kurulum/sihirbaz/Kurulum.cs`](kurulum/sihirbaz/Kurulum.cs) dosyasındadır; isterseniz `derle.bat` ile kendiniz derleyebilirsiniz.

Kurulum, bilinen Windows kurulum sihirbazları gibi adım adım ilerler:

<p align="center">
  <img src="docs/ekran/kurulum.png" alt="Kurulum sihirbazı: hoş geldiniz, bileşen seçimi, kurulum ve bitiş ekranları">
</p>

**Bileşenleri seçin** sayfasında şunları açıp kapatabilirsiniz:
- Sağ tık menüsüne "Dönüştür" (her zaman kurulur, 76 dosya türü)
- **Klasik (tam) sağ tık menüsü:** Windows 11'de "Daha fazla seçenek göster"e basmanız gerekmez
- Ctrl+Alt+D kısayol tuşu Windows açılışında başlasın
- Arka plan silme modelini şimdi indir (~170 MB; işaretlemezseniz ilk kullanımda iner)
- Masaüstüne ve Başlat menüsüne kısayol

Kurulum şunları yapar:
- Program dosyalarını `C:\Users\<siz>\.dosya-donusturucu` klasörüne koyar.
- Programı **Ayarlar → Uygulamalar** listesine ekler (oradan kaldırılabilir).
- Sonunda Gezgin bir kez kapanıp açılır (yeni menünün görünmesi için). Bu normaldir.

`Kurulum.exe` kurulumdan sonra yeniden çalıştırılırsa **Güncelle / onar** ya da **Kaldır** seçeneklerini sunar. Yeni bir sürüm çıktığında klasörü yenisiyle değiştirip **Güncelle / onar** demeniz yeterlidir; ayarlarınız korunur.

## Kullanım

### Sağ tık menüsü
Dosya(ları) seçin, sağ tıklayın, **Dönüştür** menüsünden işlemi seçin. Menüde yalnızca o dosya türüne uyan işlemler görünür (ör. PDF'e sağ tıklayınca *Word'e çevir, Sayfaları JPG yap, PDF'i sıkıştır, PDF'leri birleştir, ZIP yap*).

### Ctrl + Alt + D: yuvarlak menü
Gezgin'de veya masaüstünde dosya(ları) seçip **Ctrl+Alt+D**'ye basın. Fare imlecinin olduğu yerde yuvarlak bir seçim menüsü açılır:
- Fareyi bir dilimin üzerine getirip tıklayın ya da **1-9** tuşlarına basın.
- **← → ↑ ↓** ile gezip **Enter** ile seçebilirsiniz.
- **Tab** (ya da dairenin ortasına tıklamak) temayı değiştirir; seçtiğiniz tema hatırlanır.
- **L** dili değiştirir (Türkçe ↔ English).
- **Esc**, sağ tık ya da dairenin dışına tıklamak menüyü kapatır.

> Ctrl+Alt+D, seçimi okumak için bir anlığına Ctrl+C kullanır. Panonuzdaki metin, resim ya da kopyalanmış dosyalar hemen geri yüklenir.

### Dil / Language
Program ilk kurulumda Windows'un diliyle açılır (Türkçe Windows'ta Türkçe, diğerlerinde İngilizce). Değiştirmek için üç yol var:
- Kurulum sihirbazının ilk sayfasındaki **Dil / Language** kutusu.
- Yuvarlak menü açıkken **L** tuşu: dil hemen değişir; sağ tık menüsü, kısayol adları ve Uygulamalar kaydı da yeni dilde yeniden yazılır.
- `ayarlar.json` içinde `"dil": "tr"` ya da `"dil": "en"`.

<p align="center">
  <img src="docs/ekran/diller.png" width="720" alt="Yuvarlak menü Türkçe ve İngilizce, L tuşu ve kurulumdaki dil kutusu">
</p>

### Masaüstü ve Başlat menüsü kısayolu
Tıklayınca dosya seçme penceresi açılır, seçtiğiniz dosyalar için yuvarlak menü gelir. Dosyaları masaüstündeki simgenin **üstüne sürükleyip bırakmak** da çalışır.

### Temalar
Yuvarlak menünün 16 teması var. Bazıları sevilen oyun ve dizilerin **havasından esinlenen özgün çizimlerdir**; hiçbirinde oyun ya da dizilerin kendi görselleri, logoları kullanılmaz ve bu yapımlarla bir bağlantısı yoktur.

<p align="center">
  <img src="docs/ekran/temalar.png" alt="16 temanın hepsi">
</p>

| Tema | Esin kaynağı | Görünüm |
|---|---|---|
| **taktik** | Taktik nişancı oyunlarının silah alma menüsü | Koyu zemin, turuncu çerçeve, nişangah, "$ dosya sayısı" |
| **ajan** | Ajan seçimli nişancı oyunları | Lacivert ve mercan kırmızısı, açılı arma |
| **blok** | Blok/küp dünyası oyunları | Çim ve toprak blokları, çim küpü |
| **arcade** | Retro oyun salonu | Mor zemin, tarama çizgileri, oyun kolu |
| **efsane** | Fantastik MOBA oyunları | Gece mavisi, altın çift çerçeve, kalkan ve kılıç |
| **radyal** | – | Sade koyu daire, mavi vurgu |
| **lab** | Kimya laboratuvarı dizileri | Koyu yeşil, altıgen desen, periyodik tablo kutusu |
| **soygun** | Soygun dizileri | Siyah ve kırmızı, kasa kilidi, daktilo yazısı |
| **vadi** | Türk aksiyon dizileri | Kömür grisi, koyu kırmızı, kurt başı |
| **hamle** | İntikam dizileri | Bordo ve altın, maça ası |
| **kure** | Savaş küresi çizgi filmleri | Lacivert, turuncu ve turkuaz, üç kabuklu küre |
| **orumcek** | Örümcek kahramanlar | Kırmızı ve mavi dilimler, ağ çizgileri |
| **kahraman** | Çizgi roman | Sarı benekli zemin, kalın siyah çizgiler, "BAM!" |
| **gece** | – | Koyu, mor vurgulu |
| **sade** | – | Açık renkli, Windows benzeri |
| **retro** | – | Siyah üzerine yeşil terminal |

**Temalara kendi resminizi koymak:** Program klasöründeki `temalar` klasörüne temanın kısa adıyla bir resim kaydedin (`taktik.jpg`, `vadi.png`, `kure.webp`…). Resim dairenin ortasında yuvarlak bir rozet olarak görünür; kare resimler en iyi sonucu verir. Resmi silerseniz temanın kendi amblemi geri gelir. (Kişisel resimleriniz `.gitignore` sayesinde depoya gitmez.)

## Ayarlar

Ayarlar `C:\Users\<siz>\.dosya-donusturucu\ayarlar.json` dosyasında tutulur. Dosya, temayı ilk kez değiştirdiğinizde oluşur; yoksa Not Defteri ile kendiniz oluşturabilirsiniz:

```json
{
  "dil": "tr",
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
  "pdf_sikistir_kalite": 70
}
```

- `dil`: `tr` ya da `en`. Yazılmazsa Windows'un diline göre seçilir.
- `gif_en_fazla_sn`: GIF'e videonun ilk kaç saniyesi alınsın (0 = tamamı).
- `arkaplan_modeli`: `isnet-general-use` (varsayılan, genel amaçlı), `u2net_human_seg` (insan fotoğrafları), `birefnet-general` (en iyi kalite, çok daha yavaş ve ~900 MB).
- `pdf_sikistir_dpi` / `pdf_sikistir_kalite`: PDF sıkıştırırken resimlerin çözünürlüğü ve JPEG kalitesi. Daha küçük dosya için düşürün (ör. 96 / 60), daha net sonuç için yükseltin (ör. 150 / 80). PDF zaten küçükse yeni dosya oluşturulmaz.

## Sorun giderme

- **Menüde "Dönüştür" görünmüyor:** `Kurulum.exe` → **Güncelle / onar** yapın. Klasik menüyü kapattıysanız menü "Diğer seçenekleri göster" (ya da Shift + sağ tık) altındadır.
- **Ctrl+Alt+D çalışmıyor:** Bilgisayarı yeniden başlatın ya da **Güncelle / onar** yapın. Başka bir program aynı tuşu kullanıyorsa ekranın sağ altında uyarı çıkar.
- **"Yetkisiz değişiklikler engellendi" (Denetimli klasör erişimi):** Windows Güvenliği'nde bu özellik açıksa Belgeler/Masaüstü gibi korumalı klasörlere yazmayı engelleyebilir. *Windows Güvenliği → Virüs ve tehdit koruması → Fidye yazılımı koruması → Bir uygulamaya izin ver* bölümünden `C:\Users\<siz>\.dosya-donusturucu\venv\Scripts\pythonw.exe` dosyasına izin verin.
- **Bir dosyada hata oldu:** İlerleme penceresindeki **Ayrıntılar** düğmesi hata kaydını (`hatalar.log`) açar. Hata tekrarlıyorsa bu kaydı bir [issue](https://github.com/serkngdk06/windows-file-converter/issues) ile paylaşın.
- **Arka plan silme ilk seferde yavaş:** Model ilk kullanımda belleğe yüklenir; sonraki dosyalar daha hızlı işlenir.
- **Kurulum "Python bulunamadı" diyor:** [python.org](https://www.python.org/downloads/) adresinden Python 3.12 kurup kurulumu tekrar çalıştırın.

## Kaldırma

Üç yoldan biriyle kaldırabilirsiniz:
- **Ayarlar → Uygulamalar → Yüklü uygulamalar → Dosya Dönüştürücü → Kaldır**
- Başlat menüsünde **Dosya Dönüştürücü'yü kaldır**
- `Kurulum.exe` → **Bilgisayardan kaldır**

Sağ tık menüsü, kısayollar, Ctrl+Alt+D, Uygulamalar kaydı ve `.dosya-donusturucu` klasörü silinir. Klasik menüyü bu araç açtıysa Windows 11 menüsü eski haline döner. Dönüştürdüğünüz dosyalara dokunulmaz.

## Katkıda bulunun

Bu bir **topluluk projesi** olsun istiyoruz. Programcı olmanız gerekmez:

- 🐞 **Hata bildirin:** Bir şey çalışmadıysa [yeni bir issue açın](https://github.com/serkngdk06/windows-file-converter/issues/new/choose). Windows sürümünüzü, hangi dosyayla ne yaptığınızı ve varsa `hatalar.log` içeriğini yazın.
- 💡 **Fikir önerin:** "Şu dönüşüm de olsa" dediğiniz bir şey varsa öneri olarak açın.
- 🎨 **Tema tasarlayın:** Yeni bir yuvarlak menü teması eklemek tek bir sözlük ve isteğe bağlı küçük bir amblem çizimi kadar kolay (`uygulama/secim.py`).
- 🔧 **Kod gönderin:** Yeni bir dönüşüm eklemek genellikle tek bir fonksiyon ve listeye bir satırdır. Ayrıntılar [CONTRIBUTING.tr.md](CONTRIBUTING.tr.md) dosyasında.
- 🌍 **Çeviri:** Arayüz Türkçe ve İngilizce. Yeni bir dil eklemek için tek yapmanız gereken `uygulama/dil.py` dosyasındaki metinleri çevirmek (Almanca, Azerbaycan Türkçesi, Arapça… hepsine açığız).
- ⭐ **Yıldız verin ve paylaşın:** Projeyi beğendiyseniz yıldız vermeniz daha çok kişiye ulaşmasını sağlar.

**Yol haritası / katkı bekleyen fikirler**
- [x] İngilizce arayüz
- [ ] Daha fazla dil (`uygulama/dil.py`)
- [ ] Ayarlar penceresi (şu an `ayarlar.json` ile)
- [ ] Video kırpma / sıkıştırma
- [ ] Resim yeniden adlandırma (toplu, tarihe göre)
- [x] PDF'e şifre koyma / şifre kaldırma
- [ ] RAR / 7z açma
- [ ] Tek dosyalık, Python gerektirmeyen paket (PyInstaller)
- [ ] Dijital imzalı kurulum programı

## Nasıl çalışır? (geliştiriciler için)

```
Dosya Donusturucu\
  Kurulum.exe            kurulum sihirbazı (kurma, güncelleme, kaldırma)
  logo.png               program simgesi
  temalar\               yuvarlak menüye kendi resimleriniz
  docs\ekran\            README ekran görüntüleri (en\ altında İngilizceleri)
  README.md / README.tr.md  İngilizce / Türkçe README
  kurulum\
    kur.ps1 / kaldir.ps1 sihirbazın çalıştırdığı kurulum/kaldırma betikleri
    logo.ico, logo_ciz.py simge ve onu çizen betik
    sihirbaz\            Kurulum.exe'nin C# kaynak kodu; derle.bat ile derlenir
  uygulama\
    donustur.py          tüm dönüşümler, işlem kuyruğu ve ilerleme penceresi
    dil.py               arayüz metinleri (Türkçe / English); yeni dil buraya eklenir
    secim.py             Ctrl+Alt+D yuvarlak menüsü ve temalar (Pillow ile çizilir)
    kisayol.pyw          arka planda Ctrl+Alt+D'yi dinler; kısayol için dosya seçtirir
    menu_kayit.py        sağ tık menüsü, kısayollar ve Uygulamalar kaydı
    requirements.txt     Python paketleri
```

- **Sağ tık menüsü** `HKCU\Software\Classes\SystemFileAssociations\<uzantı>\shell` altına yazılır; yönetici izni gerekmez.
- Gezgin birden çok dosya seçildiğinde her dosya için ayrı bir işlem başlatır; `donustur.py kuyruk` bunları kilitli bir kuyrukla **tek pencerede** toplar.
- **Ctrl+Alt+D**, `RegisterHotKey` ile dinlenir; seçili dosyalar pano üzerinden (CF_HDROP) okunur ve pano hemen eski haline getirilir.
- **Kurulum sihirbazı** Windows'ta hazır bulunan .NET Framework ile derlenen tek dosyalık bir WinForms programıdır; ek bir şey kurmanız gerekmez.

**Kullanılan açık kaynak araçlar:** Python · [Pillow](https://python-pillow.org/) + [pillow-heif](https://github.com/bigcat88/pillow_heif) · [rawpy](https://github.com/letmaik/rawpy) · [rembg](https://github.com/danielgatis/rembg) · [FFmpeg](https://ffmpeg.org/) ([imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)) · [PyMuPDF](https://github.com/pymupdf/PyMuPDF) · [pdf2docx](https://github.com/ArtifexSoftware/pdf2docx) · [pywin32](https://github.com/mhammond/pywin32)

> **Lisans notu:** Bu projenin kendi kodu MIT lisanslıdır. Kurulumda indirilen kütüphanelerin her biri kendi lisansına tabidir; örneğin PyMuPDF **AGPL-3.0**, FFmpeg **LGPL/GPL** lisanslıdır.

## Lisans

[MIT](LICENSE). Özgürce kullanabilir, değiştirebilir ve dağıtabilirsiniz.
