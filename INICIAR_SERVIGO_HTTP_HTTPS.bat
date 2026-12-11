@echo off
setlocal
cd /d "%~dp0"
echo =============================================
echo ServiGo V6 - HTTPS local
echo =============================================
echo URL: https://127.0.0.1:8000/
echo El certificado local puede requerir confianza manual en Windows.
echo No uses python manage.py runserver: ese servidor solo habla HTTP.
python manage.py runserver_plus 127.0.0.1:8000 --cert-file cert.crt --key-file cert.key
endlocal
