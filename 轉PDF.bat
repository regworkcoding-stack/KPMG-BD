@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
echo ===================================
echo   KPMG 提案簡報 → PDF 轉換器
echo ===================================
echo.

cd /d "%~dp0"

:: Check if a file was dragged onto the bat
if not "%~1"=="" (
    echo 轉換: %~nx1
    py html_to_pdf.py "%~1"
    goto :done
)

:: Auto-find latest KPMG proposal
for /f "delims=" %%f in ('dir /b /o-d KPMG_提案_*.html 2^>nul') do (
    echo 找到: %%f
    py html_to_pdf.py "%%f"
    goto :done
)

echo 找不到 KPMG_提案_*.html
echo 請先從 ProposalBuilder 匯出簡報。
echo.
echo 或將 HTML 檔案拖到此 .bat 上即可轉換。

:done
echo.
pause
