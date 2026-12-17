# Windows version of split.sh. Run in PowerShell in the same folder:  powershell -ExecutionPolicy Bypass -File split.ps1
Set-Location $PSScriptRoot
$limit = 25MB; $part = 1; $size = 0; $batch = @()
Remove-Item -ErrorAction SilentlyContinue wayback_part*.zip
function Pack { if ($script:batch.Count) { Compress-Archive -Path $script:batch -DestinationPath "wayback_part$($script:part).zip"; Write-Host "made wayback_part$($script:part).zip" } }
foreach ($f in Get-ChildItem wayback_downloads -File | Sort-Object Name) {
  if ($size -gt 0 -and ($size + $f.Length) -gt $limit) { Pack; $part++; $size = 0; $batch = @() }
  $batch += $f.FullName; $size += $f.Length
}
Pack
Write-Host "Done. Upload each wayback_part*.zip into the Claude chat (one or several at a time)."
