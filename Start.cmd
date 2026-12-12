@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
if exist ".runtime\python.exe" if exist ".runtime\ready" goto run
echo 正在准备本地运行环境，请保持联网，首次约需下载 50 MB。
if not exist ".runtime" mkdir ".runtime"
curl.exe -fLsS --retry 2 --connect-timeout 20 --max-time 180 "https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip" -o ".runtime\python.zip" || goto fail
powershell.exe -NoProfile -Command "if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes('.runtime\python.zip'))).Replace('-','') -ne '52B9775FE08EB7344068FB2EA161482CD78FDCCBBE921603271CD60AAAEC5964') {exit 1}" || goto fail
tar.exe -xf ".runtime\python.zip" -C ".runtime" || goto fail
".runtime\python.exe" prepare.py || goto fail
:run
".runtime\python.exe" render.py %*
if errorlevel 1 goto fail
popd
exit /b 0
:fail
echo 启动失败，请检查上方错误、网络连接和目录写入权限。
if "%~1"=="" pause
popd
exit /b 1

