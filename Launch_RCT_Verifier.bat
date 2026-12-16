@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m engine.desktop_app %*
) else (
    where uv >nul 2>nul
    if %errorlevel%==0 (
        uv run python -m engine.desktop_app %*
    ) else (
        python -m engine.desktop_app %*
    )
)

if %errorlevel% neq 0 (
    echo.
    echo RCT Table Verifier exited with error code %errorlevel%.
    pause
)
