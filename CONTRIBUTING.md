# Contributing

**English** · [Türkçe](CONTRIBUTING.tr.md)

Thanks for wanting to help File Converter! 🎉
This guide tries to make your first contribution as easy as possible. Issues and pull requests are welcome in **English or Turkish**.

## Ways to contribute

| What do you want to do? | How |
|---|---|
| Report a bug | [Issues](https://github.com/serkngdk06/windows-file-converter/issues/new/choose) → **Bug report** |
| Suggest a feature | [Issues](https://github.com/serkngdk06/windows-file-converter/issues/new/choose) → **Feature request** |
| Add code, a theme or a translation | Fork the repo, create a branch, open a pull request |

Before starting something big, open an issue to share the idea, so nobody does the same work twice.

## Development setup

1. Install Windows 10/11 and **Python 3.12** (from python.org).
2. Clone the repository:
   ```powershell
   git clone https://github.com/serkngdk06/windows-file-converter.git
   cd windows-file-converter
   ```
3. Install the program on your own computer from your working copy:
   ```powershell
   powershell -ExecutionPolicy Bypass -File kurulum\kur.ps1 -Dil en
   ```
   This copies `uygulama\` to `%USERPROFILE%\.dosya-donusturucu\uygulama`. Run the command again after changing the code.
4. To try a conversion without the menu:
   ```powershell
   %USERPROFILE%\.dosya-donusturucu\venv\Scripts\python.exe uygulama\donustur.py dene pdfsikistir C:\path\file.pdf
   ```
5. To preview the round menu in a theme and language:
   ```powershell
   %USERPROFILE%\.dosya-donusturucu\venv\Scripts\python.exe uygulama\secim.py kahraman en
   ```

> The code uses Turkish names (`donustur` = convert, `secim` = selection, `dil` = language, `ayarlar` = settings, `kurulum` = setup). If something is unclear, just ask in an issue.

## Adding a new conversion

All conversions live in `uygulama/donustur.py`.

1. Add a line to the `ISLEMLER` list:
   ```python
   Islem("key", "Turkish label", "short note", "CATEGORY", {".ext1", ".ext2"}),
   ```
   If it turns several files into **one** output (like merging PDFs or ZIP), add `toplu=True`.
2. Write the function that does the work:
   - per file: `def yap_key(p: Path, a: dict) -> Path`
   - batch: `def yap_key(dosyalar, a, ilerleme) -> Path`

   Write the output **next to the original** and get its name from `benzersiz(...)`; never modify the original file. On failure raise a `RuntimeError` with a message from `dil.py` (see below).
3. Register the function in `YAPICILAR` (or `TOPLU_YAPICILAR`).
4. If you added a new file type, add its extension set to the `tum = sorted(...)` line in `menu_kayit.py`.
5. Add any new package to `requirements.txt`.
6. Add the action's Turkish and English names to `ISLEM_METIN` in `uygulama/dil.py`, and any new messages to `METIN` in both languages; use them in code with `_("key")`.
7. Update the "What can it do?" table in both READMEs.

The right-click menu and the round menu pick up the new action automatically.

## Adding a language

All interface texts are in `uygulama/dil.py`:

1. Add the language code (e.g. `"de"`) to `DILLER` and its name to `DIL_ADLARI`.
2. Add a new section with the same keys to `METIN`, `ISLEM_METIN` and `TEMA_METIN` and translate it. Missing keys fall back to Turkish.
3. Optionally map the Windows language in `sistem_dili()`. The setup wizard (`Kurulum.cs`) and `kur.ps1` / `kaldir.ps1` currently know only Turkish and English.

The **L** key in the round menu cycles through the languages.

## Adding a theme

Themes are in the `TANIMLAR` dictionary in `uygulama/secim.py`. The easiest way is to copy an existing theme and change its colours, fonts and title. Add the English title to `TEMA_METIN` in `dil.py`. You can also write a small `_amblem_...` drawing function and add it to `AMBLEMLER`.

⚠️ **Copyright:** themes must use **original drawings only**. Don't add logos, character art or screenshots of games, shows, films or brands. Being inspired by the *mood* of something is fine; copying its artwork is not.

Check with the preview that the theme looks right with every slice count (2 to 9) and attach a screenshot to your pull request.

## Changing the setup wizard

The wizard source is `kurulum/sihirbaz/Kurulum.cs`. It's compiled with the .NET Framework compiler that ships with Windows:

```powershell
kurulum\sihirbaz\derle.bat
```

The output is `Kurulum.exe` in the repository root; rebuild it and include it in your pull request if you change the source. The actual install work is done by `kurulum/kur.ps1` and `kurulum/kaldir.ps1`.

## Code rules

- Never hard-code user-facing text: put it in `dil.py` in **Turkish and English** and use `_("key")`.
- Nothing may need administrator rights; everything stays in `HKCU` and the user's folder.
- Files must never be sent to the internet. If a feature needs a cloud service, open an issue to discuss it first.
- `kaldir.ps1` must undo everything you add (registry, shortcuts, files).
- Python: close to PEP 8, lines up to ~110 characters.

## Pull request checklist

- [ ] I installed my change with `kur.ps1` and tried it with real files
- [ ] Uninstalling (`Kurulum.exe` → Uninstall) removes everything I added
- [ ] New texts are in `dil.py` in both languages
- [ ] I updated the READMEs (and screenshots if needed)
- [ ] I didn't add copyrighted images or personal information

## Code of conduct

Be respectful and constructive. Answer beginners' questions patiently. This project exists to learn and build together.

Thank you! 💛
