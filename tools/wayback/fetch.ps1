# Windows version of fetch.sh. Run in PowerShell:  powershell -ExecutionPolicy Bypass -File fetch.ps1
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force wayback_downloads | Out-Null
foreach ($url in Get-Content urls.txt) {
  if (-not $url) { continue }
  $stamp = [regex]::Match($url, 'web/(\d+)id_/').Groups[1].Value
  $rest = $url -replace '^https://web.archive.org/web/\d+id_/https?://', ''
  $name = $rest -replace '[^A-Za-z0-9.]+', '_'
  $out = "wayback_downloads/${stamp}__${name}"
  if ((Test-Path $out) -and ((Get-Item $out).Length -gt 0)) { Write-Host "have   $out"; continue }
  Write-Host "fetch  $url"
  try { Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing } catch { Write-Host "FAILED $url"; Remove-Item -ErrorAction SilentlyContinue $out }
  Start-Sleep -Seconds 4
}
Compress-Archive -Force wayback_downloads wayback_downloads.zip
Write-Host "Done. Upload wayback_downloads.zip into the Claude chat."
