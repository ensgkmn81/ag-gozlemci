# Ag Gozlemci - Windows gorevlerini durdurup yeniden baslatir.
$ErrorActionPreference = "Stop"
$gorevler = @("AgGozlemci", "AgPanel")
$bulunan = @()

foreach ($ad in $gorevler) {
    if (Get-ScheduledTask -TaskName $ad -ErrorAction SilentlyContinue) {
        $bulunan += $ad
        Stop-ScheduledTask -TaskName $ad -ErrorAction SilentlyContinue
        Write-Host "Durduruldu: $ad"
    }
}

if ($bulunan.Count -eq 0) {
    Write-Warning "Kurulu gorev bulunamadi (AgGozlemci / AgPanel). Once Kur_ve_Baslat.bat ile kurulum yapin."
    exit 1
}

# Portlarin (47811 / 8080) ve veritabani kilidinin serbest kalmasi icin kisa bekleme
for ($i = 0; $i -lt 10; $i++) {
    $calisan = $false
    foreach ($ad in $bulunan) {
        $t = Get-ScheduledTask -TaskName $ad -ErrorAction SilentlyContinue
        if ($t -and $t.State -eq "Running") {
            $calisan = $true
            break
        }
    }
    if (-not $calisan) { break }
    Start-Sleep -Milliseconds 500
}

foreach ($ad in $bulunan) {
    Start-ScheduledTask -TaskName $ad
    Write-Host "Baslatildi: $ad"
}
