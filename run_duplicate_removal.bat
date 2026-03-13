@echo off
REM Batch script to remove duplicates from MPRBuilderLocators.properties
REM This script will automatically detect Python and run the duplicate removal utility

echo ====================================================================
echo MPR Locators Duplicate Removal Utility
echo ====================================================================
echo.

REM Try to find Python
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Found Python installation
    python remove_duplicates.py -f "data\website_docs\MPRBuilderLocators.properties"
    goto :done
)

REM Try python3
where python3 >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Found Python3 installation
    python3 remove_duplicates.py -f "data\website_docs\MPRBuilderLocators.properties"
    goto :done
)

REM Try py launcher
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Found Python launcher (py)
    py remove_duplicates.py -f "data\website_docs\MPRBuilderLocators.properties"
    goto :done
)

echo ERROR: Python not found in PATH
echo Please install Python from python.org or Microsoft Store
goto :end

:done
echo.
echo ====================================================================
echo Processing complete!
echo Check the output files in data\website_docs\ directory
echo ====================================================================

:end
pause
