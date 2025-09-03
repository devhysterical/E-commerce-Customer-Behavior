@echo off
echo 🚀 E-commerce Customer Behavior Analysis - Excel Files
echo.
echo Choose which Excel file to open:
echo.
echo 1. Basic Analysis (online_retail_analysis.xlsx)
echo    - Raw data and basic summaries
echo.
echo 2. Advanced Analysis (online_retail_advanced_analysis.xlsx) 
echo    - Pre-calculated metrics and segmentation
echo.
echo 3. Interactive Dashboard (online_retail_dashboard.xlsx)
echo    - Charts, visualizations, and formatted dashboards
echo.
set /p choice="Enter your choice (1, 2, or 3): "

if "%choice%"=="1" (
    echo Opening Basic Analysis...
    start "" "data\processed\online_retail_analysis.xlsx"
) else if "%choice%"=="2" (
    echo Opening Advanced Analysis...
    start "" "data\processed\online_retail_advanced_analysis.xlsx"
) else if "%choice%"=="3" (
    echo Opening Interactive Dashboard...
    start "" "data\processed\online_retail_dashboard.xlsx"
) else (
    echo Invalid choice. Opening Interactive Dashboard by default...
    start "" "data\processed\online_retail_dashboard.xlsx"
)

echo.
echo ✅ Excel file should be opening...
echo.
echo 💡 Analysis Tips:
echo • Use filters and pivot tables for deeper insights
echo • Charts are ready for presentation
echo • Refer to docs/Excel_Analysis_Guide.md for detailed instructions
echo.
pause
