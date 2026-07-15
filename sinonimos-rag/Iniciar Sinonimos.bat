@echo off
title Dicionario de Sinonimos - Rocha Pombo
cd /d "%~dp0"

if defined SINONIMOS_PYTHON (
    "%SINONIMOS_PYTHON%" run.py
) else (
    py run.py
)

echo.
echo O servidor foi encerrado.
pause
