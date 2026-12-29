# Ag Gozlemci - Windows kurulumu (Gorev Zamanlayici)
# Oturum acildiginda gozlemci.py ve app.py penceresiz (pythonw) ve dusuk oncelikle baslar.
#
# Kullanim (PowerShell):
#   powershell -ExecutionPolicy Bypass -File kurulum\windows_kur.ps1
#   powershell -ExecutionPolicy Bypass -File kurulum\windows_kur.ps1 -Yonetici   # GERCEK gateway aksiyonu icin (yonetici PowerShell gerekir)
#   powershell -ExecutionPolicy Bypass -File kurulum\windows_kur.ps1 -PanelYok   # sadece gozlemci
param(
    [switch]$Yonetici,
    [switch]$PanelYok
)
$ErrorActionPreference = "Stop"
$Kok = Split-Path -Parent $PSScriptRoot

# pythonw.exe bul (konsol penceresi acmayan Python)
$pyw = $null
$adaylar = @(Get-Command pythonw.exe, python.exe, python3.exe, py.exe -All -ErrorAction SilentlyContinue |
             Where-Object { $_.Source -notlike "*WindowsApps*" })
foreach ($a in $adaylar) {
    if ($a.Name -like "pythonw*") { $pyw = $a.Source; break }
    try {
        $yol = & $a.Source -c "import sys,os;print(os.path.join(os.path.dirname(sys.executable),'pythonw.exe'))" 2>$null
        if ($yol -and (Test-Path $yol)) { $pyw = $yol; break }
    } catch {}
}
if (-not $pyw) {
    $olasi = @(
        "$env:LOCALAPPDATA\Python\bin\pythonw.exe",
        "$env:LOCALAPPDATA\Python\pythoncore-*\pythonw.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python*\pythonw.exe",
        "C:\Python*\pythonw.exe"
    )
    foreach ($desen in $olasi) {
        $bulunan = Get-Item $desen -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bulunan) { $pyw = $bulunan.FullName; break }
    }
}
if (-not $pyw) {
    Write-Error "pythonw.exe bulunamadi. Python'u python.org'dan kurun (Add to PATH secili olsun)."
}
Write-Host "Python: $pyw"

if ($Yonetici) {
    $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $admin) { Write-Error "-Yonetici icin PowerShell'i 'Yonetici olarak calistir' ile acin." }
    $seviye = "Highest"
} else {
    $seviye = "Limited"
}

$kullanici = "$env:USERDOMAIN\$env:USERNAME"
$tetik     = New-ScheduledTaskTrigger -AtLogOn -User $kullanici
$sorumlu   = New-ScheduledTaskPrincipal -UserId $kullanici -LogonType Interactive -RunLevel $seviye
$ayarlar   = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
               -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew `
               -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1)
$ayarlar.Priority = 7   # dusuk oncelik (0 en yuksek, 10 en dusuk)

function Gorev-Kaydet($ad, $betik, $aciklama) {
    $eylem = New-ScheduledTaskAction -Execute $pyw -Argument "`"$Kok\$betik`"" -WorkingDirectory $Kok
    Register-ScheduledTask -TaskName $ad -Action $eylem -Trigger $tetik -Principal $sorumlu `
        -Settings $ayarlar -Description $aciklama -Force | Out-Null
    Start-ScheduledTask -TaskName $ad
    Write-Host "Gorev kuruldu ve baslatildi: $ad"
}

Gorev-Kaydet "AgGozlemci" "gozlemci.py" "Ag RTT / paket kaybi gozlemcisi (ICMP + HTTPS hibrit)"
if (-not $PanelYok) {
    Gorev-Kaydet "AgPanel" "app.py" "Ag gozlemci yerel paneli (http://127.0.0.1:8080)"
}
Write-Host ""
Write-Host "Tamam. Panel: http://127.0.0.1:8080   Log: $Kok\logs\gozlemci.log"
