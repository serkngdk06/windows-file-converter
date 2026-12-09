param([switch]$KlasikMenuYok, [switch]$BaslangicYok, [switch]$ModelYok, [switch]$Masaustu, [switch]$BaslatYok,
      [switch]$GezginYok, [ValidateSet('tr','en')][string]$Dil = '')
$ErrorActionPreference = 'Stop'
$OutputEncoding = [Console]::OutputEncoding = [Text.Encoding]::UTF8
$Kaynak = Split-Path -Parent $PSScriptRoot
$Motor  = Join-Path $env:USERPROFILE '.dosya-donusturucu'

if (-not $Dil) { $Dil = if ((Get-UICulture).TwoLetterISOLanguageName -eq 'tr') { 'tr' } else { 'en' } }
function L($tr, $en) { if ($Dil -eq 'en') { $en } else { $tr } }
function Adim($n, $yazi) { Write-Host "`n[$n/6] $yazi" -ForegroundColor Cyan }

Write-Host (L '=== Dosya Dönüştürücü kurulumu ===' '=== File Converter setup ===') -ForegroundColor Yellow

# 1) Python (3.10 - 3.13, Microsoft Store sürümü hariç)
Adim 1 (L 'Python aranıyor...' 'Looking for Python...')
function Python-Bul {
    $adaylar = @()
    foreach ($v in '312','311','313','310') {
        $adaylar += "$env:LOCALAPPDATA\Programs\Python\Python$v\python.exe"
        $adaylar += "$env:ProgramFiles\Python$v\python.exe"
    }
    foreach ($a in $adaylar) { if (Test-Path $a) { return $a } }
    return $null
}
$Py = Python-Bul
if (-not $Py) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw (L 'Python bulunamadı ve winget yok. https://www.python.org/downloads/ adresinden Python 3.12 kurup kurulumu tekrar çalıştırın.' 'Python was not found and winget is missing. Install Python 3.12 from https://www.python.org/downloads/ and run setup again.')
    }
    Write-Host (L '   Uygun Python yok, Python 3.12 kuruluyor (yalnızca bu kullanıcı için)...' '   No suitable Python, installing Python 3.12 (for this user only)...')
    winget install --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Host
    $Py = Python-Bul
    if (-not $Py) { throw (L 'Python 3.12 kurulamadı. https://www.python.org adresinden kurup tekrar deneyin.' 'Python 3.12 could not be installed. Install it from https://www.python.org and try again.') }
}
Write-Host "   $(L 'Kullanılan' 'Using'): $Py"

# 2) Çalışan kısayol dinleyicisini durdur, dosyaları kopyala
Adim 2 (L 'Uygulama dosyaları kopyalanıyor...' 'Copying program files...')
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like '*kisayol.pyw*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
# İnternetten indirilen ZIP'ten çıkan dosyalardaki "internetten geldi" işaretini kaldır
Get-ChildItem -Path $Kaynak -Recurse -File -ErrorAction SilentlyContinue | Unblock-File -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path "$Motor\uygulama", "$Motor\kurulum" | Out-Null
Copy-Item -Path "$Kaynak\uygulama\*" -Destination "$Motor\uygulama" -Recurse -Force
Set-Content -Path "$Motor\kaynak.txt" -Value $Kaynak -Encoding UTF8
New-Item -ItemType Directory -Force -Path "$Kaynak\temalar" | Out-Null
if (Test-Path "$Kaynak\logo.png") { Copy-Item "$Kaynak\logo.png" "$Motor\logo.png" -Force }
# Kaldırma için kurulum programını ve betiği programın yanına koy
foreach ($f in 'kaldir.ps1', 'logo.ico') {
    if (Test-Path "$PSScriptRoot\$f") { Copy-Item "$PSScriptRoot\$f" "$Motor\kurulum\$f" -Force }
}
if (Test-Path "$Kaynak\Kurulum.exe") {
    Copy-Item "$Kaynak\Kurulum.exe" "$Motor\kurulum\Kurulum.exe" -Force -ErrorAction SilentlyContinue
}

# 3) Sanal ortam ve paketler
Adim 3 (L 'Gerekli paketler kuruluyor (ilk seferde birkaç dakika sürebilir)...' 'Installing required packages (may take a few minutes the first time)...')
$VPy = "$Motor\venv\Scripts\python.exe"
if (-not (Test-Path $VPy)) { & $Py -m venv "$Motor\venv"; if ($LASTEXITCODE) { throw (L 'Sanal ortam oluşturulamadı.' 'Could not create the virtual environment.') } }
& $VPy -m pip install --upgrade pip --quiet --disable-pip-version-check
& $VPy -m pip install -r "$Motor\uygulama\requirements.txt" --quiet --disable-pip-version-check
if ($LASTEXITCODE) { throw (L 'Paketler kurulamadı (internet bağlantısını kontrol edin).' 'Packages could not be installed (check your internet connection).') }

# 4) Arka plan silme modeli
if ($ModelYok) {
    Adim 4 (L 'Arka plan silme modeli atlandı (ilk kullanımda indirilecek).' 'Background removal model skipped (downloads on first use).')
} else {
    Adim 4 (L 'Arka plan silme modeli indiriliyor (~170 MB, bir kez)...' 'Downloading the background removal model (~170 MB, once)...')
    & $VPy "$Motor\uygulama\donustur.py" model-indir
    if ($LASTEXITCODE) { Write-Host (L '   Model şimdi indirilemedi; ilk kullanımda indirilecek.' '   Model could not be downloaded now; it will download on first use.') -ForegroundColor DarkYellow }
}

# 5) Sağ tık menüsü, kısayollar, Uygulamalar listesi
Adim 5 (L 'Sağ tık menüsü, kısayollar ve Ctrl+Alt+D kaydediliyor...' 'Registering the right-click menu, shortcuts and Ctrl+Alt+D...')
$ek = @('--dil', $Dil)
if (-not $KlasikMenuYok) { $ek += '--klasik-menu' }
if ($BaslangicYok) { $ek += '--baslangic-yok' }
if ($Masaustu) { $ek += '--masaustu' }
if ($BaslatYok) { $ek += '--baslat-yok' }
& $VPy "$Motor\uygulama\menu_kayit.py" kur @ek
if ($LASTEXITCODE) { throw (L 'Menü kaydedilemedi.' 'Could not register the menu.') }
if (-not $BaslangicYok) {
    Start-Process -FilePath "$Motor\venv\Scripts\pythonw.exe" -ArgumentList "`"$Motor\uygulama\kisayol.pyw`"" -WorkingDirectory "$Motor\uygulama"
}

# 6) Gezgin'i yenile (yeni menü ve simgeler görünsün)
if ($GezginYok) {
    Adim 6 (L 'Gezgin yenilemesi atlandı.' 'Skipped restarting File Explorer.')
} else {
    Adim 6 (L 'Gezgin yeniden başlatılıyor...' 'Restarting File Explorer...')
    Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer }
}

Write-Host ("`n" + (L "Kurulum tamam! Bir dosyaya sağ tıklayın -> 'Dönüştür', ya da dosyayı seçip Ctrl+Alt+D'ye basın." "Setup complete! Right-click a file -> 'Convert', or select files and press Ctrl+Alt+D.")) -ForegroundColor Green
