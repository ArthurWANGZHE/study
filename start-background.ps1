$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$taskPython = Join-Path (Split-Path (Get-Command conda).Source -Parent) '../envs/auto-electronics/python.exe'
$taskPython = [IO.Path]::GetFullPath($taskPython)
if (-not (Test-Path -LiteralPath $taskPython)) { throw '未找到 auto-electronics 环境；请先 conda env create -f environment.yml' }
if (-not (Test-Path -LiteralPath (Join-Path $taskRoot 'dist/index.html'))) { throw '请先运行 npm run build' }
$taskListener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($taskListener) { throw '端口 8000 已被占用；请先关闭已有服务，或直接访问 http://127.0.0.1:8000' }
$taskProcess = Start-Process -FilePath $taskPython -ArgumentList @('-m','uvicorn','backend.main:app','--host','127.0.0.1','--port','8000') -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $taskRoot 'server.stdout.log') -RedirectStandardError (Join-Path $taskRoot 'server.stderr.log') -PassThru
@{pid=$taskProcess.Id;python=$taskPython;root=$taskRoot} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $taskRoot '.local-server.json') -Encoding utf8
Write-Output '服务已启动：http://127.0.0.1:8000（停止：运行 stop.ps1）'
