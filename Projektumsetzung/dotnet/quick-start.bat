@echo off
REM Quick Start Script for Unihockey Stats System

echo ========================================
echo Unihockey Stats - Quick Start
echo ========================================
echo.

echo 1. Checking .NET 8 SDK...
dotnet --version
if %errorlevel% neq 0 (
    echo ERROR: .NET 8 SDK not found!
    echo Please install .NET 8 SDK from https://dotnet.microsoft.com/download
    pause
    exit /b 1
)

echo.
echo 2. Restoring NuGet packages...
cd dotnet
dotnet restore
if %errorlevel% neq 0 (
    echo ERROR: Package restoration failed!
    pause
    exit /b 1
)

echo.
echo 3. Building solution...
dotnet build
if %errorlevel% neq 0 (
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup complete!
echo ========================================
echo.
echo Next steps:
echo 1. Configure SQL Server connection in: src\WebApi\appsettings.Development.json
echo 2. Start WebApi:     cd src\WebApi && dotnet run
echo 3. Start Dashboard: cd src\BlazorServer && dotnet run
echo 4. Open MAUI App in Visual Studio 2022
echo.
pause
