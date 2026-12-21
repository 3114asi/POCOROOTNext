@echo off
setlocal
set "ROOT=%~dp0"

where py >nul 2>&1
if %errorlevel%==0 (
    py -3 "%ROOT%core\pocoroot.py" %*
    exit /b %errorlevel%
)

where python >nul 2>&1
if %errorlevel%==0 (
    python "%ROOT%core\pocoroot.py" %*
    exit /b %errorlevel%
)

echo [-] Python 3 is required. Download it from https://www.python.org/downloads/
exit /b 1
