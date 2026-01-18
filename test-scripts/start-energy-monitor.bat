@echo off
REM Quick Start Script for Energy Measurements
REM This script helps you run energy measurements with HWiNFO

echo.
echo ========================================================
echo   ENERGY MEASUREMENT QUICK START
echo ========================================================
echo.
echo This script will help you measure energy consumption
echo for all frontend frameworks using HWiNFO.
echo.
echo Prerequisites:
echo   1. All 4 frameworks are running (React, Vue, Svelte, Angular)
echo   2. HWiNFO is installed and open
echo   3. All unnecessary applications are closed
echo.
echo --------------------------------------------------------
echo.

:MENU
echo Choose an option:
echo.
echo   1. Run ALL measurements (all frameworks, all scenarios)
echo   2. Run measurements for ONE framework only
echo   3. Run 10 repetitions (for statistical validity)
echo   4. View measurement guide
echo   5. Analyze existing data
echo   6. Exit
echo.
set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" goto RUN_ALL
if "%choice%"=="2" goto RUN_ONE
if "%choice%"=="3" goto RUN_MULTIPLE
if "%choice%"=="4" goto VIEW_GUIDE
if "%choice%"=="5" goto ANALYZE
if "%choice%"=="6" goto EXIT
goto MENU

:RUN_ALL
echo.
echo Running all measurements...
echo.
cd test-scripts
node run-all-measurements.js
cd ..
goto MENU

:RUN_ONE
echo.
echo Choose framework:
echo   1. React
echo   2. Vue
echo   3. Svelte
echo   4. Angular
echo.
set /p fw="Enter choice (1-4): "

if "%fw%"=="1" set framework=react
if "%fw%"=="2" set framework=vue
if "%fw%"=="3" set framework=svelte
if "%fw%"=="4" set framework=angular

echo.
echo Running measurements for %framework%...
echo.
cd test-scripts
node run-all-measurements.js --framework %framework%
cd ..
goto MENU

:RUN_MULTIPLE
echo.
echo Choose framework:
echo   1. React
echo   2. Vue
echo   3. Svelte
echo   4. Angular
echo   5. All frameworks
echo.
set /p fw="Enter choice (1-5): "

if "%fw%"=="1" set framework=react
if "%fw%"=="2" set framework=vue
if "%fw%"=="3" set framework=svelte
if "%fw%"=="4" set framework=angular
if "%fw%"=="5" set framework=

echo.
if "%framework%"=="" (
    echo Running 10 repetitions for ALL frameworks...
    cd test-scripts
    node run-all-measurements.js --runs 10
    cd ..
) else (
    echo Running 10 repetitions for %framework%...
    cd test-scripts
    node run-all-measurements.js --framework %framework% --runs 10
    cd ..
)
goto MENU

:VIEW_GUIDE
echo.
echo Opening measurement guide...
start docs\HWINFO_MEASUREMENT_GUIDE.md
goto MENU

:ANALYZE
echo.
echo Running analysis on existing data...
echo.
cd analysis
python analyze-hwinfo.py
cd ..
echo.
echo Press any key to continue...
pause >nul
goto MENU

:EXIT
echo.
echo Goodbye!
echo.
exit /b 0
