$env:PYTHONPATH="$PSScriptRoot\.buildtools"
python -m PyInstaller --clean --noconfirm --onefile --windowed --name LifeOS-v0.8.1 --icon lifeos.ico --add-data 'sounds/*.wav;sounds' --add-data 'lifeos.ico;.' --hidden-import pystray._win32 --exclude-module numpy --exclude-module matplotlib --exclude-module IPython --exclude-module scipy lifeos.py

