@echo off
setlocal
cd /d "%~dp0"
echo =============================================
echo AppServiGo - HTTP y HTTPS para desarrollo
echo =============================================
echo HTTPS: https://127.0.0.1:8000/
echo HTTP : http://127.0.0.1:8001/
echo.
echo Se abriran dos ventanas. No ejecutes otro servidor en esos puertos.
start "AppServiGo HTTPS" cmd /k "cd /d ""%~dp0"" && python manage.py runserver"
start "AppServiGo HTTP" cmd /k "cd /d ""%~dp0"" && python manage.py runserver_http"
timeout /t 3 >nul
start "" "https://127.0.0.1:8000/"
endlocal
