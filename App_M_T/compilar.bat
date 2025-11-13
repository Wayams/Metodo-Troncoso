@echo off
REM ============================================
REM Script de compilación - Método Troncoso
REM ============================================

echo ============================================
echo MÉTODO TRONCOSO - Compilador a .exe
echo ============================================
echo.

REM Verificar que Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no está instalado o no está en PATH
    echo Por favor instala Python desde https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python detectado correctamente
echo.

REM Instalar dependencias
echo [2/5] Instalando dependencias...
pip install -r requirements.txt --break-system-packages
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)
echo.

REM Limpiar compilaciones anteriores
echo [3/5] Limpiando compilaciones anteriores...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "__pycache__" rmdir /s /q __pycache__
echo.

REM Compilar con PyInstaller usando el archivo .spec
echo [4/5] Compilando aplicación...
echo Esto puede tardar varios minutos...
pyinstaller MetodoTroncoso.spec --clean
if errorlevel 1 (
    echo ERROR: Falló la compilación
    pause
    exit /b 1
)
echo.

REM Verificar que se creó el ejecutable
if not exist "dist\MetodoTroncoso.exe" (
    echo ERROR: No se generó el ejecutable
    pause
    exit /b 1
)

echo [5/5] Compilación completada exitosamente!
echo.
echo ============================================
echo El archivo ejecutable está en:
echo dist\MetodoTroncoso.exe
echo ============================================
echo.
echo Tamaño del archivo:
for %%A in ("dist\MetodoTroncoso.exe") do echo %%~zA bytes
echo.

pause
