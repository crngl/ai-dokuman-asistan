@echo off
REM Bu script, AI İnternet Asistanı masaüstü uygulamasını kolayca başlatmak içindir.

cd /d "%~dp0"

REM Eğer sanal ortamın varsa burayı kendine göre düzenleyebilirsin, örnek:
REM call venv\Scripts\activate

python gui_app.py

pause

