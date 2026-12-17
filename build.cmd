@echo off
setlocal
set "ROOT=%~dp0"
set "OUTPUT=%ROOT%dist"
set "BUILD=%ROOT%build"

if exist "%OUTPUT%\TriangleRasterization.exe" (
    echo ERROR: "%OUTPUT%\TriangleRasterization.exe" already exists.
    echo Move or rename the existing file before building again.
    exit /b 1
)

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python was not found on PATH.
    exit /b 1
)

python -c "import tkinter; import PIL; import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python needs tkinter, Pillow and PyInstaller.
    echo Install Pillow and PyInstaller with: python -m pip install Pillow PyInstaller
    echo Tkinter must be included in your Python installation.
    exit /b 1
)

if not exist "%BUILD%" mkdir "%BUILD%"
if errorlevel 1 (
    echo ERROR: Could not create the build directory.
    exit /b 1
)

python -m PyInstaller --noconfirm --onefile --windowed ^
    --name TriangleRasterization ^
    --distpath "%OUTPUT%" ^
    --workpath "%BUILD%\pyinstaller" ^
    --specpath "%BUILD%" ^
    "%ROOT%main.py"
if errorlevel 1 (
    echo ERROR: The executable build failed.
    exit /b 1
)

if not exist "%OUTPUT%\TriangleRasterization.exe" (
    echo ERROR: The executable was not created.
    exit /b 1
)
echo Build complete: "%OUTPUT%\TriangleRasterization.exe"
echo Scripts and GIFs remain separate. Put the scripts folder beside the exe.
exit /b 0
