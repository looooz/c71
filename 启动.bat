@echo off
chcp 65001 >nul
title 运势占卜工具

echo.
echo ====================================
echo     ✨ 运势占卜工具 启动脚本 ✨
echo ====================================
echo.

cd /d "%~dp0"

echo [1/3] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Python，请先安装 Python 3.8+
    echo    下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "delims=" %%i in ('python --version') do set PYVER=%%i
echo ✅ %PYVER%

echo.
echo [2/3] 安装后端依赖...
cd /d "%~dp0backend"
pip install flask flask-cors -q
echo ✅ 依赖安装完成

python -c "from app import init_db; init_db()"
echo ✅ 数据库初始化完成

echo.
echo [3/3] 启动服务...
echo.

cd /d "%~dp0"

echo 🌙 启动后端服务 (端口 5000)...
start "后端服务 - 运势占卜" cmd /k "cd /d %~dp0backend && python app.py"

echo 🌸 启动前端服务 (端口 8080)...
start "前端服务 - 运势占卜" cmd /k "cd /d %~dp0frontend && python -m http.server 8080"

echo.
echo ====================================
echo   🎉 服务启动完成！
echo ====================================
echo.
echo 📱 前端地址: http://localhost:8080
echo 🔧 后端地址: http://localhost:5000
echo.
echo 💡 浏览器将自动打开...
echo.

timeout /t 3 /nobreak >nul

start "" "http://localhost:8080"

echo.
echo 此窗口可以关闭，服务将在另外两个窗口中运行
echo 如需停止服务，请关闭后端和前端的窗口
echo.
pause
