@echo off
setlocal
cd /d "%~dp0"

echo Instalando dependencias do programa...
python -m pip install -r requirements.txt
if errorlevel 1 goto erro

echo Instalando PyInstaller...
python -m pip install -r requirements-build.txt
if errorlevel 1 goto erro

echo Gerando executavel...
python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  Acervus.spec
if errorlevel 1 goto erro

if exist "..\Executaveis" copy /y "dist\Acervus.exe" "..\Executaveis\Acervus-Windows.exe"

echo.
echo Executavel criado em:
echo %cd%\dist\Acervus.exe
echo.
pause
exit /b 0

:erro
echo.
echo Falha ao gerar o executavel. Verifique as mensagens acima.
pause
exit /b 1
