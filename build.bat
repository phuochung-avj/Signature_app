@echo off
echo Building PDF Signature App...

pyinstaller --onefile --windowed --name "EI_Digital_Signature_App" signature_app.py

echo Build completed!
echo Check the 'dist' folder for EI_Digital_Signature_App.exe
pause