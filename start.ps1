$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'dist/index.html'))) {
    npm run build
    if ($LASTEXITCODE -ne 0) { throw '前端构建失败' }
}
conda run --no-capture-output -n auto-electronics python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
