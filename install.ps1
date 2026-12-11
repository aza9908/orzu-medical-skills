# Установка навыков для группы Orzu Medical (Windows). Запуск: powershell -ExecutionPolicy Bypass -File install.ps1
$src = Join-Path $PSScriptRoot "skills"
$dest = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
# Каждый навык ставится заново целиком: старая папка удаляется, чтобы в ней не остались
# файлы прежней версии или одноимённого навыка из другого набора.
Get-ChildItem $src -Directory | ForEach-Object {
    $target = Join-Path $dest $_.Name
    if (Test-Path $target) { Remove-Item -Path $target -Recurse -Force }
    Copy-Item -Path $_.FullName -Destination $dest -Recurse -Force
}
Write-Host ""
Write-Host "Готово. Установлены навыки: $((Get-ChildItem $src -Directory).Name -join ', ')"
Write-Host "Перезапустите Claude Code и наберите /airl-context"
