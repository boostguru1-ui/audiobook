@echo off
chcp 65001 > nul
echo ========================================
echo   PRODUKT-PIPELINE SYSTEM
echo ========================================
echo.
echo Wählen Sie eine Option:
echo.
echo 1. System testen
echo 2. Pipeline ausführen (ohne Upload)
echo 3. Pipeline ausführen (mit Upload)
echo 4. UI starten (alte Version)
echo 5. Ergebnisse anzeigen
echo 6. Beenden
echo.
set /p choice="Ihre Wahl (1-6): "
echo.

if "%choice%"=="1" (
    echo Führe Systemtest aus...
    python test_system.py
    pause
    goto :eof
)

if "%choice%"=="2" (
    echo Starte Pipeline ohne Upload...
    python run_pipeline.py --no-upload
    pause
    goto :eof
)

if "%choice%"=="3" (
    echo Starte Pipeline mit Upload...
    python run_pipeline.py
    pause
    goto :eof
)

if "%choice%"=="4" (
    echo Starte UI...
    python link_scraper_ui.py
    pause
    goto :eof
)

if "%choice%"=="5" (
    echo Zeige Ergebnisse...
    echo.
    echo JSON Dateien in output\:
    dir output\*.json /b
    echo.
    echo Excel/CSV Dateien in exports\:
    dir exports\*.* /b
    echo.
    echo Bilder in produkt_bilder\:
    dir produkt_bilder\*.jpg /b | find /c /v ""
    echo.
    pause
    goto :eof
)

if "%choice%"=="6" (
    echo Auf Wiedersehen!
    timeout /t 2 > nul
    goto :eof
)

echo Ungültige Wahl!
pause