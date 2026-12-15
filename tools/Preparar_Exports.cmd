@echo off
setlocal
if "%~1"=="" (
  python "%~dp0kitty_prepare_exports.py" "%~dp0..\Kitty" --watch
) else (
  python "%~dp0kitty_prepare_exports.py" "%~1" --watch
)
if errorlevel 1 pause

