<p align="center">
  <img src="logo.png" width="128" alt="File Converter logo">
</p>

<p align="center"><b>English</b> · <a href="README.tr.md">Türkçe</a></p>

<h1 align="center">File Converter <sub>(Dosya Dönüştürücü)</sub></h1>

<p align="center">
  A free, open-source file converter for Windows, in English and Turkish.<br>
  <b>Right-click a file → Convert</b>, or select files and press <b>Ctrl + Alt + D</b>.<br>
  Everything runs on your own computer; your files are never uploaded anywhere.
</p>

<p align="center">
  <a href="https://github.com/serkngdk06/windows-file-converter/releases/latest"><b>⬇ Download</b></a> ·
  <a href="#what-can-it-do">Features</a> ·
  <a href="#installation">Install</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#contributing">Contribute</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6" alt="Windows 10 | 11">
  <img src="https://img.shields.io/badge/python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license">
  <img src="https://img.shields.io/badge/contributions-welcome-brightgreen" alt="Contributions welcome">
</p>

---

<p align="center">
  <img src="docs/ekran/demo.gif" width="720" alt="Demo: select files, press Ctrl+Alt+D, pick an action from the round menu, change theme and language">
</p>

## What is this?

File Converter is an **open-source Windows tool** that puts the file tasks people need every day in one place: turning an iPhone photo into a JPG, pulling the audio out of a video, removing a photo's background, turning a Word file into a PDF, shrinking a huge PDF, zipping files up…

You don't need to upload anything to a website or open a separate program for each task. Right-click the file and you're done. Even background removal runs with an AI model **entirely on your computer**.

The project is **open to everyone**. A new conversion, a new theme, a bug fix, a translation or just an idea: every contribution is welcome. See [Contributing](#contributing) below and [CONTRIBUTING.md](CONTRIBUTING.md).

## What can it do?

| Action | Works on | Result |
|---|---|---|
| **Convert to JPG** | PNG, WEBP, HEIC (iPhone), BMP, TIFF, GIF and camera RAW (CR2, CR3, NEF, ARW, DNG, ORF, RW2, RAF…) | `name.jpg` |
| **Convert to PNG** | All images (including JPG) | `name.png` |
| **Remove background** | All images | `name_arkaplansiz.png` (transparent) |
| **Resize / compress** | All images | `name_kucuk.jpg` (long edge 1920 px) |
| **Make PDF** | All images (several files become one PDF, sorted by name) | `Birlesik.pdf` |
| **Remove location / EXIF** | JPG, PNG, WEBP, HEIC… | `name_temiz.jpg` (location, camera and date removed) |
| **Extract audio as MP3** | Video (MP4, MOV, MKV, AVI, WEBM…) and audio (WAV, M4A, OGG, FLAC, AAC, WMA, OPUS…) | `name.mp3` |
| **Convert to GIF** | Videos | `name.gif` (480 px wide, 12 fps) |
| **Convert to MP4** | MOV, MKV, AVI, WMV, WEBM… | `name.mp4` (H.264, plays everywhere) |
| **Convert to PDF** | Word (DOC, DOCX, RTF, ODT, TXT), Excel (XLS, XLSX, CSV, ODS), PowerPoint (PPT, PPTX, ODP) | `name.pdf` (uses the installed Microsoft Office) |
| **Convert to Word** | PDF | `name.docx` |
| **Pages to JPG** | PDF | one page: `name.jpg`, several pages: a `name_sayfalar\` folder |
| **Compress PDF** | PDF (especially scanned or photo-heavy documents) | `name_kucuk.pdf` (images reduced to 120 dpi, text untouched) |
| **Merge PDFs** | Several PDFs (sorted by name) | `Birlesik.pdf` |
| **Protect PDF** | PDF | `name_sifreli.pdf` (asks for a password, needed to open it) |
| **Remove PDF password** | PDF | `name_sifresiz.pdf` (asks for the password, saves an unlocked copy) |
| **Make ZIP** | Any supported file (several files become one ZIP) | one file: `name.zip`, several: `FolderName.zip` |
| **Extract ZIP** | ZIP | a `name\` folder |

- Results are saved **next to the original file**; the original is never changed. If a file with the same name exists, a new name such as `name (1).jpg` is used.
- When you select several files they are all processed in one window, one after another.
- Photo orientation (EXIF rotation) is kept, and file names with non-English characters work fine.
- Output file suffixes (`_kucuk`, `_temiz`, `Birlesik`…) are currently Turkish in both languages.

**Example:** Select four scanned PDFs and choose *Compress PDF*. A small window in the corner shows the progress; when it's done, **Open folder** takes you to the results. In our tests a 9.7 MB scanned A4 page went down to 0.8 MB.

<p align="center">
  <img src="docs/ekran/en/ilerleme.png" width="460" alt="Progress window while working and when finished">
</p>

## Installation

### Requirements
- **Windows 10** (1809 or later) or **Windows 11**. No administrator rights needed.
- An internet connection for the first install and about **1.2 GB** of free space.
- Python is **not** required: if it's missing, setup installs Python 3.12 for your user only (via winget).
- Microsoft Office for Word / Excel / PowerPoint → PDF. Everything else works without Office.

### Steps
1. Download `windows-file-converter-x.y.z.zip` from [**Releases**](https://github.com/serkngdk06/windows-file-converter/releases/latest) (or **Code → Download ZIP** on this page).
2. Right-click the ZIP and choose **Extract All**. Keep the folder somewhere permanent (e.g. Documents or Desktop); your theme pictures live there.
3. Double-click **`Kurulum.exe`** in the folder. On the first page, pick **English** in the **Dil / Language** box.

> **"Windows protected your PC" warning:** click **More info → Run anyway**. It appears because the installer isn't digitally signed. Its source code is in [`kurulum/sihirbaz/Kurulum.cs`](kurulum/sihirbaz/Kurulum.cs), and you can build it yourself with `derle.bat`.

Setup works like any familiar Windows installer, step by step:

<p align="center">
  <img src="docs/ekran/en/kurulum.png" alt="Setup wizard: welcome, choose components, installing and finish pages">
</p>

On the **Choose components** page you can turn these on or off:
- "Convert" in the right-click menu (always installed, 76 file types)
- **Classic (full) right-click menu:** on Windows 11 you won't need "Show more options"
- Start the Ctrl+Alt+D hotkey with Windows
- Download the background removal model now (~170 MB; otherwise it downloads on first use)
- Desktop and Start menu shortcuts

What setup does:
- Puts the program files in `C:\Users\<you>\.dosya-donusturucu`.
- Adds the program to **Settings → Apps** (you can uninstall it from there).
- Restarts File Explorer once at the end so the new menu appears. This is normal.

If you run `Kurulum.exe` again after installing, it offers **Update / repair** or **Uninstall**. When a new version comes out, replace the folder with the new one and choose **Update / repair**; your settings are kept.

## Usage

### Right-click menu
Select file(s), right-click, and pick an action from the **Convert** menu. Only the actions that fit that file type appear (for a PDF: *Convert to Word, Pages to JPG, Compress PDF, Merge PDFs, Make ZIP*).

### Ctrl + Alt + D: the round menu
Select file(s) in File Explorer or on the desktop and press **Ctrl+Alt+D**. A round menu opens where your mouse pointer is:
- Point at a slice and click, or press **1-9**.
- Move with **← → ↑ ↓** and choose with **Enter**.
- **Tab** (or clicking the centre of the circle) changes the theme; your choice is remembered.
- **L** switches the language (Türkçe ↔ English).
- **Esc**, a right-click, or clicking outside the circle closes the menu.

> Ctrl+Alt+D briefly uses Ctrl+C to read the selection. Whatever was on your clipboard (text, image or copied files) is put back right away.

### Language
On first install the program follows your Windows language (Turkish Windows → Turkish, anything else → English). There are three ways to change it:
- The **Dil / Language** box on the first page of the setup wizard.
- Press **L** while the round menu is open. The language changes at once, and the right-click menu, shortcut names and the Apps entry are rewritten in the new language.
- Set `"dil": "en"` or `"dil": "tr"` in `ayarlar.json`.

<p align="center">
  <img src="docs/ekran/diller.png" width="720" alt="The round menu in Turkish and English, the L key, and the language box in setup">
</p>

### Desktop and Start menu shortcut
Clicking it opens a file picker and then the round menu for the files you chose. You can also **drag files onto the desktop icon**.

### Themes
The round menu has 16 themes. Some are **original drawings inspired by the mood** of popular games and shows; none of them use the games' or shows' own artwork or logos, and the project has no affiliation with them. Theme names are short Turkish identifiers.

<p align="center">
  <img src="docs/ekran/en/temalar.png" alt="All 16 themes">
</p>

| Theme | Inspired by | Look |
|---|---|---|
| **taktik** | Buy menus in tactical shooters | Dark background, orange frame, crosshair |
| **ajan** | Agent-based tactical shooters | Navy and coral red, angled crest |
| **blok** | Block/cube world games | Grass and dirt blocks, grass cube |
| **arcade** | Retro arcades | Purple background, scanlines, joystick |
| **efsane** | Fantasy MOBA games | Midnight blue, double gold frame, shield and sword |
| **radyal** | – | Plain dark circle, blue accent |
| **lab** | Chemistry lab TV dramas | Dark green, hex pattern, periodic table tile |
| **soygun** | Heist TV series | Black and red, safe dial, typewriter text |
| **vadi** | Turkish action series | Charcoal grey, dark red, wolf head |
| **hamle** | Revenge dramas | Burgundy and gold, ace of spades |
| **kure** | Battle-sphere cartoons | Navy, orange and turquoise, three-shell sphere |
| **orumcek** | Spider heroes | Red and blue slices, web lines |
| **kahraman** | Comic books | Yellow halftone, bold black lines, "BAM!" |
| **gece** | – | Dark with a purple accent |
| **sade** | – | Light, Windows-like |
| **retro** | – | Green-on-black terminal |

**Putting your own picture in a theme:** save a picture named after the theme (`taktik.jpg`, `vadi.png`, `kure.webp`…) in the `temalar` folder inside the program folder. It appears as a round badge in the middle of the circle; square pictures look best. Delete it to get the theme's own emblem back. (Your personal pictures never reach the repository, thanks to `.gitignore`.)

## Settings

Settings live in `C:\Users\<you>\.dosya-donusturucu\ayarlar.json`. The file is created the first time you change the theme or language; you can also create it yourself in Notepad:

```json
{
  "dil": "en",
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

- `dil`: language, `en` or `tr`. If missing, it follows Windows.
- `tema`: theme name. `jpg_kalite` / `kucult_px` / `kucult_kalite`: JPG quality, resize long edge and quality.
- `mp3_bitrate`, `gif_genislik` (GIF width), `gif_fps`, `gif_en_fazla_sn`: how many seconds of the video go into a GIF (0 = all).
- `arkaplan_modeli`: background removal model. `isnet-general-use` (default, general), `u2net_human_seg` (photos of people), `birefnet-general` (best quality, much slower, ~900 MB).
- `pdf_sikistir_dpi` / `pdf_sikistir_kalite`: image resolution and JPEG quality when compressing PDFs. Lower them for smaller files (e.g. 96 / 60), raise them for sharper results (e.g. 150 / 80). If the PDF is already small, no new file is created.

## Troubleshooting

- **"Convert" doesn't appear in the menu:** run `Kurulum.exe` → **Update / repair**. If you turned the classic menu off, the item is under "Show more options" (or Shift + right-click).
- **Ctrl+Alt+D does nothing:** restart the computer or run **Update / repair**. If another program uses the same keys, a notice appears in the bottom-right corner.
- **"Unauthorized changes blocked" (Controlled folder access):** if this Windows Security feature is on, it can block writing to protected folders such as Documents or Desktop. Go to *Windows Security → Virus & threat protection → Ransomware protection → Allow an app* and allow `C:\Users\<you>\.dosya-donusturucu\venv\Scripts\pythonw.exe`.
- **A file failed:** the **Details** button in the progress window opens the error log (`hatalar.log`). If it keeps happening, share that log in an [issue](https://github.com/serkngdk06/windows-file-converter/issues).
- **Background removal is slow the first time:** the model loads into memory on first use; later files are faster.
- **Setup says Python was not found:** install Python 3.12 from [python.org](https://www.python.org/downloads/) and run setup again.

## Uninstalling

Any of these works:
- **Settings → Apps → Installed apps → File Converter → Uninstall**
- **Uninstall File Converter** in the Start menu
- `Kurulum.exe` → **Uninstall from this computer**

The right-click menu, shortcuts, Ctrl+Alt+D, the Apps entry and the `.dosya-donusturucu` folder are removed. If this tool turned on the classic menu, Windows 11's menu goes back to normal. Your converted files are not touched.

## Contributing

We'd like this to be a **community project**. You don't have to be a programmer:

- 🐞 **Report a bug:** if something didn't work, [open an issue](https://github.com/serkngdk06/windows-file-converter/issues/new/choose). Include your Windows version, what you did with which file, and the contents of `hatalar.log` if there is one.
- 💡 **Suggest an idea:** "it would be great if it could also…" — open a feature request.
- 🎨 **Design a theme:** a new round-menu theme is one dictionary plus an optional small emblem drawing (`uygulama/secim.py`).
- 🔧 **Send code:** a new conversion is usually one function and one line in a list. Details in [CONTRIBUTING.md](CONTRIBUTING.md).
- 🌍 **Translate:** the interface is Turkish and English. Adding a language only means translating the texts in `uygulama/dil.py` (German, Azerbaijani, Arabic… all welcome).
- ⭐ **Star and share:** if you like the project, a star helps more people find it.

**Roadmap / ideas waiting for contributors**
- [x] English interface
- [ ] More languages (`uygulama/dil.py`)
- [ ] Translated output file names
- [ ] A settings window (currently `ayarlar.json`)
- [ ] Video trimming / compression
- [ ] Batch renaming of photos (by date)
- [x] Add / remove PDF passwords
- [ ] Extract RAR / 7z
- [ ] A single-file package that doesn't need Python (PyInstaller)
- [ ] A digitally signed installer

## How it works (for developers)

```
Dosya Donusturucu\
  Kurulum.exe            setup wizard (install, update, uninstall)
  logo.png               program icon
  temalar\               your own pictures for the round menu
  docs\ekran\            README screenshots (English ones in en\)
  kurulum\
    kur.ps1 / kaldir.ps1 install / uninstall scripts the wizard runs
    logo.ico, logo_ciz.py icon and the script that draws it
    sihirbaz\            C# source of Kurulum.exe; build with derle.bat
  uygulama\
    donustur.py          all conversions, the job queue and the progress window
    dil.py               interface texts (Türkçe / English); add new languages here
    secim.py             the Ctrl+Alt+D round menu and themes (drawn with Pillow)
    kisayol.pyw          listens for Ctrl+Alt+D in the background; file picker for the shortcut
    menu_kayit.py        right-click menu, shortcuts and Apps entry
    requirements.txt     Python packages
```

- The **right-click menu** is written under `HKCU\Software\Classes\SystemFileAssociations\<ext>\shell`, so no admin rights are needed.
- When several files are selected, Explorer starts one process per file; `donustur.py kuyruk` gathers them with a locked queue into **one window**.
- **Ctrl+Alt+D** is registered with `RegisterHotKey`; the selected files are read through the clipboard (CF_HDROP) and the clipboard is restored immediately.
- The **setup wizard** is a single-file WinForms program compiled with the .NET Framework that ships with Windows, so nothing extra is needed.
- The code uses Turkish names for variables and functions. Don't let that stop you: ask in an issue whenever something is unclear.

**Open-source tools used:** Python · [Pillow](https://python-pillow.org/) + [pillow-heif](https://github.com/bigcat88/pillow_heif) · [rawpy](https://github.com/letmaik/rawpy) · [rembg](https://github.com/danielgatis/rembg) · [FFmpeg](https://ffmpeg.org/) ([imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)) · [PyMuPDF](https://github.com/pymupdf/PyMuPDF) · [pdf2docx](https://github.com/ArtifexSoftware/pdf2docx) · [pywin32](https://github.com/mhammond/pywin32)

> **License note:** this project's own code is MIT licensed. Each library downloaded during setup has its own license; for example PyMuPDF is **AGPL-3.0** and FFmpeg is **LGPL/GPL**.

## License

[MIT](LICENSE). Free to use, change and share.
