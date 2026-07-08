@echo off
cd /d "c:\Users\LENOVO\OneDrive - Mawell\QR Payment\qrpayment\ksher_sdk_python"

:loop
call myenv\Scripts\activate.bat
python -m uvicorn main:app --host 0.0.0.0 --port 4740
echo [%date% %time%] รอ 5 วินาที แล้วจะรันใหม่...
timeout /t 5
goto loop

