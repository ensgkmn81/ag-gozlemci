# Ag Gozlemci - Windows gorevlerini durdurur ve kaldirir (veriler silinmez).
foreach ($ad in "AgGozlemci", "AgPanel") {
    if (Get-ScheduledTask -TaskName $ad -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $ad -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $ad -Confirm:$false
        Write-Host "Kaldirildi: $ad"
    }
}
