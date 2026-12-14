$registryKey = "HKCU:\Software\Google\Chrome\NativeMessagingHosts\com.ytmp3.host"
$manifestPath = Join-Path $PSScriptRoot "com.ytmp3.host.json"

New-Item -Path $registryKey -Value $manifestPath -Force | Out-Null
Write-Host "Registered the YTMP3 host: $manifestPath"
