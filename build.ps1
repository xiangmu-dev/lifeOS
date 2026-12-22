$env:PYTHONPATH="$PSScriptRoot\.buildtools"
python -m PyInstaller --clean --noconfirm --onefile --windowed --name LifeOS-v0.6 --icon lifeos.ico --add-data 'click.wav;.' --add-data 'lifeos.ico;.' --hidden-import pystray._win32 --exclude-module numpy --exclude-module matplotlib --exclude-module IPython --exclude-module scipy lifeos.py

