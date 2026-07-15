@echo off
REM ============================================================
REM  Dicionarios MCP - instala o servidor, testa e mostra a
REM  configuracao pronta para colar no Claude Desktop.
REM  Duplo clique neste arquivo (dentro da pasta "server").
REM ============================================================
title Dicionarios MCP - Instalar e Testar
cd /d "%~dp0"

echo.
echo === Dicionarios MCP =========================================
echo.

REM --- 1. Encontrar o Python ---
set "PYLAUNCH="
where py >nul 2>&1 && set "PYLAUNCH=py"
if not defined PYLAUNCH (
    where python >nul 2>&1 && set "PYLAUNCH=python"
)
if not defined PYLAUNCH (
    echo [ERRO] Python nao encontrado. Instale o Python 3.10+ em https://python.org
    echo        (marque "Add Python to PATH" durante a instalacao) e rode de novo.
    echo.
    pause
    exit /b 1
)

REM --- 2. Criar o ambiente virtual (uma vez) ---
if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual ^(.venv^) ...
    %PYLAUNCH% -m venv .venv
)
set "VPY=%~dp0.venv\Scripts\python.exe"

REM --- 3. Instalar / atualizar o servidor ---
echo Instalando o servidor ^(mcp SDK^) ...
"%VPY%" -m pip install --quiet --upgrade pip
"%VPY%" -m pip install --quiet -e .
if errorlevel 1 (
    echo [ERRO] Falha ao instalar. Verifique sua conexao e tente de novo.
    echo.
    pause
    exit /b 1
)

REM --- 4. Descobrir o combined.json do Ad Verbum (opcional) ---
if not defined DICT_RAG_DATA (
    for %%D in (
        "%USERPROFILE%\OneDrive\Desktop\dict-rag\data"
        "%USERPROFILE%\Desktop\dict-rag\data"
        "%~dp0..\dicionario\data"
    ) do (
        if not defined DICT_RAG_DATA if exist "%%~D\combined.json" set "DICT_RAG_DATA=%%~D"
    )
)
if defined DICT_RAG_DATA echo Ad Verbum encontrado em: %DICT_RAG_DATA%

REM --- 5. Autoteste + configuracao pronta para colar ---
echo.
"%VPY%" -m dicionarios_mcp.selftest

echo.
echo Pronto. Copie o bloco JSON acima, cole no arquivo indicado e
echo reinicie o Claude Desktop. Pode fechar esta janela.
echo.
pause
