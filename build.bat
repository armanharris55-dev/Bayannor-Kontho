@echo off
pip install -r requirements.txt
python main.py --make-icon
pyinstaller --noconfirm --noconsole --name Kotha --icon kotha.ico --collect-all faster_whisper --collect-all ctranslate2 --collect-all onnxruntime --collect-all av --exclude-module tkinter --exclude-module matplotlib main.py
if exist models xcopy /E /I /Y models dist\Kotha\models
echo.
echo তৈরি হয়েছে: dist\Kotha\Kotha.exe
if "%1"=="" pause
