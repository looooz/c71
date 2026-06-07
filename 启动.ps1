# 运势占卜工具 - 一键启动脚本
# 使用方法: 右键 -> 使用 PowerShell 运行

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "   ✨ 运势占卜工具 启动中... ✨" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

# 检查 Python
Write-Host "[1/3] 检查 Python 环境..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ 未检测到 Python，请先安装 Python 3.8+" -ForegroundColor Red
    Write-Host "   下载地址: https://www.python.org/downloads/" -ForegroundColor Gray
    Read-Host "按回车键退出"
    exit 1
}

# 安装依赖
Write-Host ""
Write-Host "[2/3] 安装后端依赖..." -ForegroundColor Yellow
$backendDir = Join-Path $scriptDir "backend"
Set-Location $backendDir
pip install flask flask-cors -q 2>&1 | Out-Null
Write-Host "✅ 依赖安装完成" -ForegroundColor Green

# 初始化数据库
python -c "from app import init_db; init_db(); print('DB initialized')" | Out-Null
Write-Host "✅ 数据库初始化完成" -ForegroundColor Green

Set-Location $scriptDir

# 启动服务
Write-Host ""
Write-Host "[3/3] 启动服务..." -ForegroundColor Yellow
Write-Host ""

# 启动后端
$backendJob = Start-Job -ScriptBlock {
    param($workDir)
    Set-Location "$workDir\backend"
    python app.py
} -ArgumentList $scriptDir

# 等待后端启动
Start-Sleep -Seconds 2

# 启动前端
$frontendDir = Join-Path $scriptDir "frontend"
$frontendJob = Start-Job -ScriptBlock {
    param($workDir)
    Set-Location "$workDir\frontend"
    python -m http.server 8080
} -ArgumentList $scriptDir

Start-Sleep -Seconds 1

Write-Host "====================================" -ForegroundColor Green
Write-Host "   🎉 服务启动成功！" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
Write-Host ""
Write-Host "📱 前端地址: http://localhost:8080" -ForegroundColor White
Write-Host "🔧 后端地址: http://localhost:5000" -ForegroundColor White
Write-Host ""
Write-Host "💡 浏览器应该会自动打开，如果没有请手动访问上面的地址" -ForegroundColor Gray
Write-Host ""
Write-Host "⚠️  请勿关闭此窗口，关闭窗口将停止服务" -ForegroundColor Yellow
Write-Host "   按 Ctrl+C 或关闭窗口停止服务" -ForegroundColor Gray
Write-Host ""

# 打开浏览器
try {
    Start-Process "http://localhost:8080"
} catch {}

# 等待用户中断
try {
    Write-Host "服务运行中... 按 Ctrl+C 停止" -ForegroundColor Gray
    while ($true) {
        Start-Sleep -Seconds 1
    }
} finally {
    Write-Host ""
    Write-Host "正在停止服务..." -ForegroundColor Yellow
    Stop-Job $backendJob -ErrorAction SilentlyContinue | Out-Null
    Stop-Job $frontendJob -ErrorAction SilentlyContinue | Out-Null
    Remove-Job $backendJob -Force -ErrorAction SilentlyContinue | Out-Null
    Remove-Job $frontendJob -Force -ErrorAction SilentlyContinue | Out-Null
    Write-Host "✅ 服务已停止" -ForegroundColor Green
}
