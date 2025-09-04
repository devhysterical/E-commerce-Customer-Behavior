@echo off
echo 🚀 E-commerce Customer Behavior Analysis - Power BI Setup
echo.
echo Choose an option:
echo.
echo 1. Open Power BI data folder (CSV files)
echo 2. View Power BI Implementation Guide
echo 3. View DAX Measures Template
echo 4. Launch Power BI Desktop (if installed)
echo 5. Create fresh Power BI export
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo Opening Power BI data folder...
    start "" "data\powerbi\"
) else if "%choice%"=="2" (
    echo Opening Power BI Implementation Guide...
    start "" "docs\PowerBI_Implementation_Guide.md"
) else if "%choice%"=="3" (
    echo Opening DAX Measures Template...
    start "" "docs\PowerBI_DAX_Measures.md"
) else if "%choice%"=="4" (
    echo Launching Power BI Desktop...
    start "" "C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe"
    if errorlevel 1 (
        echo Power BI Desktop not found in default location.
        echo Please install Power BI Desktop from Microsoft Store or microsoft.com
    )
) else if "%choice%"=="5" (
    echo Creating fresh Power BI export...
    & "D:/Data_Learning/E-commerce Customer Behavior/.venv/Scripts/python.exe" scripts/create_powerbi_export.py
    echo.
    echo Export completed! Files are in data/powerbi/ folder.
) else (
    echo Invalid choice. Opening data folder by default...
    start "" "data\powerbi\"
)

echo.
echo ✅ Action completed!
echo.
echo 💡 Quick Start for Power BI:
echo 1. Import all CSV files from data/powerbi/ folder
echo 2. Create relationships as shown in the guide
echo 3. Add DAX measures from the template
echo 4. Build your dashboards!
echo.
echo 📖 For detailed instructions, see docs/PowerBI_Implementation_Guide.md
echo.
pause
