@echo off
setlocal
cd /d "%~dp0\.."
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if not exist dist mkdir dist
py -m PyInstaller --noconfirm --clean --onefile --windowed --name kiyamet-mesaisi-windows games\kiyamet_mesaisi.py
py -m PyInstaller --noconfirm --clean --onefile --windowed --name sinsi-cocuk-3d-windows games\sinsi_cocuk_3d.py
py -m PyInstaller --noconfirm --clean --onefile --windowed --name koy-0317-windows games\koy_0317.py
echo.
echo Tamamlandi. EXE dosyalari dist klasorunde.
pause
