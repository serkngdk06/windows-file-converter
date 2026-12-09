param([switch]$GezginYok, [ValidateSet('tr','en')][string]$Dil = '')
if (-not $Dil) { $Dil = if ((Get-UICulture).TwoLetterISOLanguageName -eq 'tr') { 'tr' } else { 'en' } }
function L($tr, $en) { if ($Dil -eq 'en') { $en } else { $tr } }
$OutputEncoding = [Console]::OutputEncoding = [Text.Encoding]::UTF8
$Motor = Join-Path $env:USERPROFILE '.dosya-donusturucu'
Write-Host (L '=== Dosya Dönüştürücü kaldırılıyor ===' '=== Uninstalling File Converter ===') -ForegroundColor Yellow

Write-Host ('[1/3] ' + (L 'Çalışan parçalar durduruluyor...' 'Stopping running parts...'))
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like '*dosya-donusturucu*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Write-Host ('[2/3] ' + (L 'Sağ tık menüsü, kısayollar ve kayıtlar siliniyor...' 'Removing the right-click menu, shortcuts and registry entries...'))
$VPy = "$Motor\venv\Scripts\python.exe"
if (Test-Path $VPy) { & $VPy "$Motor\uygulama\menu_kayit.py" kaldir }
# Python olmasa da (ya da yarım kaldıysa) kalanları doğrudan sil
Get-ChildItem 'HKCU:\Software\Classes\SystemFileAssociations' -ErrorAction SilentlyContinue |
    ForEach-Object { Remove-Item "$($_.PSPath)\shell\DosyaDonusturucu" -Recurse -Force -ErrorAction SilentlyContinue }
Get-ChildItem 'HKCU:\Software\Classes' | Where-Object { $_.PSChildName -like 'DosyaDonusturucu.*' } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
if (Test-Path "$Motor\klasik_menu_bizden") {
    Remove-Item 'HKCU:\Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}' -Recurse -Force -ErrorAction SilentlyContinue
}
Remove-Item 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\DosyaDonusturucu' -Recurse -Force -ErrorAction SilentlyContinue
foreach ($ad in 'Dosya Dönüştürücü', 'File Converter') {
    Remove-Item "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\$ad (Ctrl+Alt+D).lnk" -ErrorAction SilentlyContinue
    Remove-Item "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\$ad" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item "$([Environment]::GetFolderPath('Desktop'))\$ad.lnk" -ErrorAction SilentlyContinue
}

Write-Host ('[3/3] ' + (L 'Program dosyaları siliniyor (Python paketleri ve model)...' 'Deleting program files (Python packages and model)...'))
Remove-Item $Motor -Recurse -Force -ErrorAction SilentlyContinue

if (-not $GezginYok) {
    Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer }
}

Write-Host ("`n" + (L 'Kaldırıldı. Dönüştürdüğünüz dosyalara dokunulmadı.' 'Uninstalled. Your converted files were not touched.')) -ForegroundColor Green
