# 새 컴퓨터에서 한 번만 실행:  powershell -ExecutionPolicy Bypass -File .\setup.ps1
# g++/gdb(MinGW-w64), Python, VS Code C/C++ 확장을 설치합니다. 이미 있으면 건너뜁니다.

$gpp = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin\g++.exe"
if (Test-Path $gpp) { Write-Host "[OK] g++ 설치됨" }
else {
    Write-Host "[..] g++/gdb 설치 중 (MinGW-w64 WinLibs)"
    winget install --id BrechtSanders.WinLibs.POSIX.UCRT -e --accept-source-agreements --accept-package-agreements
}

if (Get-Command python -ErrorAction SilentlyContinue) { Write-Host "[OK] Python 설치됨" }
else {
    Write-Host "[..] Python 설치 중"
    winget install --id Python.Python.3.13 -e --accept-source-agreements --accept-package-agreements
}

if (Get-Command code -ErrorAction SilentlyContinue) {
    code --install-extension ms-vscode.cpptools
} else {
    Write-Host "[!!] VS Code 의 'code' 명령이 없습니다. VS Code 설치 후 C/C++ 확장(ms-vscode.cpptools)을 설치하세요."
}

Write-Host "`n완료. VS Code 를 완전히 종료한 뒤 Baekjoon-Algorithm.code-workspace 를 여세요."
