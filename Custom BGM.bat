@echo off
rem Opens the Custom BGM window. Needs the Python that the Super3DX+ setup uses.
cd /d "%~dp0"
title Custom BGM for Super3DX+
if not exist "files\custom_bgm.py" (
  echo Please unzip the whole folder first, then open this file from the unzipped folder.
  pause
  exit /b 1
)
set "PY="
python --version >nul 2>nul && set "PY=python"
if not defined PY py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
  echo Python was not found. Run setup.bat in your Super3DX+ folder first: it installs Python and builds the game.
  pause
  exit /b 1
)
echo Keep this window open while you use the mod's window.
%PY% "files\custom_bgm.py"
if errorlevel 1 pause
