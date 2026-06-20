@echo off
echo ================================================
echo  LinguaAI Frontend - Fix and Start
echo ================================================
echo.

echo [1/3] Clearing Next.js cache...
if exist .next (
    rmdir /s /q .next
    echo  Cache cleared!
) else (
    echo  No cache found
)
echo.

echo [2/3] Clearing node_modules cache...
if exist node_modules\.cache (
    rmdir /s /q node_modules\.cache
    echo  Node cache cleared!
) else (
    echo  No node cache found
)
echo.

echo [3/3] Starting development server...
echo  This will open on http://localhost:3000
echo  Press Ctrl+C to stop the server
echo.
npm run dev

pause
