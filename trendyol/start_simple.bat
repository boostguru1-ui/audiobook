@echo off
chcp 65001 > nul
cls
echo.
echo PRODUCT PIPELINE SYSTEM
echo ================================
echo.
echo Options:
echo 1. Test system
echo 2. Run pipeline (no upload)
echo 3. Run pipeline (with upload)
echo 4. Start UI
echo 5. Show results
echo 6. Exit
echo.
set /p choice=Your choice (1-6): 
echo.

if "%choice%"=="1" goto test
if "%choice%"=="2" goto pipeline_no_upload
if "%choice%"=="3" goto pipeline_upload
if "%choice%"=="4" goto ui
if "%choice%"=="5" goto results
if "%choice%"=="6" goto exit

echo Invalid choice!
pause
goto :eof

:test
echo Testing system...
python test_system.py
pause
goto :eof

:pipeline_no_upload
echo Running pipeline (no upload)...
python run_pipeline.py --no-upload
pause
goto :eof

:pipeline_upload
echo Running pipeline (with upload)...
echo Note: Make sure API keys are configured!
python run_pipeline.py
pause
goto :eof

:ui
echo Starting UI...
python link_scraper_ui.py
pause
goto :eof

:results
echo Showing results...
echo.
echo JSON files in output\:
dir output\*.json /b
echo.
echo Excel/CSV files in exports\:
dir exports\*.* /b
echo.
echo Images in produkt_bilder\:
dir produkt_bilder\*.jpg /b | find /c /v ""
echo.
pause
goto :eof

:exit
echo Goodbye!
timeout /t 2 > nul