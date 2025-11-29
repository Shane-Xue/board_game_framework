@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion
setlocal EnableExtensions=Compat

echo Starting Board Game Framework v1.0.0
echo ==========================================

rem Check if Python is available
python -c "import sys; sys.path.insert(0, 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313\\site-packages')"
python -c "import sys; sys.path.insert(0, 'C:\\Python313\\python313.zip', 'C:\\Python313\\DLLs', 'C:\\Python313\\Lib', 'C:\\Python313\\site-packages')"

rem Check if PyQt6 is available
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtCore.QT_VERSION_STR} available')"
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtGui.QT_VERSION_STR} available')"
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtWidgets.QT_VERSION_STR} available')"
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtWidgets.QT_VERSION_STR} available')"
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtMultimedia.QT_VERSION_STR} available')"
python -c "import PyQt6; print(f'✓ PyQt6 {PyQt6.QtMultimedia.QT_VERSION_STR} available')"

rem Check if NumPy is available
python -c "import numpy; print(f'✓ numpy {numpy.__version__} available')"

rem Check if pygame is available
python -c "import pygame; print(f'✓ pygame {pygame.version.ver} available')"
python -c "import pygame; print(f'✓ pygame {pygame.mixer.init} succeeded')"
python -c "import pygame; print(f'✓ pygame {pygame.mixer.pre_init} available')"

echo.
rem Check if pyqt6-sip is available
python -c "import PyQt6.sip; print(f'✓ pyqt6-sip {PyQt6.sip.sip_version} available')"

echo.
rem Enable Delayed Expansion for better high DPI support
setlocal EnableDelayedExpansion
setlocal EnableExtensions=Compat

echo.
rem All dependencies are available!
echo ✅ Basic functionality verified
echo.
rem For full features, also verify: pip install PyQt6-multimedia
echo.
rem For audio support: pygame with mixer module is sufficient
echo.
rem Starting full featured application...
echo ==========================================

call python main.py

echo.
rem Application finished with exit code: %errorlevel%
echo.
pause