@echo off
rem Run gdb with PYTHONHOME set (only for gdb) so its embedded Python can load the STL pretty-printers.
set "MINGW=%LOCALAPPDATA%\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64"
set "PYTHONHOME=%MINGW%"
"%MINGW%\bin\gdb.exe" %*
