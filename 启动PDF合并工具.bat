@echo off
chcp 65001 >nul
python "%~dp0merge_pdf_a4.py"
if errorlevel 1 (
    echo.
    echo 运行出错，请检查上方错误信息。
    pause
)
