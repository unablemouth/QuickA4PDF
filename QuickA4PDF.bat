@echo off
chcp 65001 >nul
python "%~dp0merge_pdf_a4.py"
if errorlevel 1 (
    echo.
    echo QuickA4PDF exited with an error. Check the message above.
    pause
)
