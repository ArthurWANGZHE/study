$ErrorActionPreference = 'Stop'
$taskFile = Join-Path $PSScriptRoot '.local-server.json'
if (-not (Test-Path -LiteralPath $taskFile)) { Write-Output '没有由后台启动脚本记录的服务。'; exit }
$taskService = Get-Content -LiteralPath $taskFile -Raw | ConvertFrom-Json
$taskProcess = Get-CimInstance Win32_Process -Filter "ProcessId=$($taskService.pid)"
if ($taskProcess -and $taskProcess.ExecutablePath -ieq $taskService.python -and $taskProcess.CommandLine -like '*uvicorn backend.main:app*') {
    Stop-Process -Id $taskService.pid
    Write-Output 'AutoLab 后台服务已停止。'
} elseif ($taskProcess) { throw '进程信息不匹配，未终止该进程。' }
Remove-Item -LiteralPath $taskFile
