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

# 단축키는 VS Code 사용자 설정에만 넣을 수 있음 (워크스페이스 단위 불가)
$kb = "$env:APPDATA\Code\User\keybindings.json"
$binds = @'
    { "key": "ctrl+alt+r", "command": "workbench.action.tasks.runTask", "args": "BOJ: 직접 입력으로 실행 (현재 파일)" },
    { "key": "ctrl+alt+n", "command": "workbench.action.tasks.runTask", "args": "BOJ: 새 문제" }
'@
if (-not (Test-Path $kb)) {
    New-Item -ItemType Directory -Force (Split-Path $kb) | Out-Null
    [IO.File]::WriteAllText($kb, "[`n$binds`n]`n", (New-Object Text.UTF8Encoding $false))
    Write-Host "[OK] 단축키 추가 (Ctrl+Alt+R 직접 입력 실행, Ctrl+Alt+N 새 문제)"
} elseif ((Get-Content $kb -Raw -Encoding UTF8) -match "BOJ: ") { Write-Host "[OK] 단축키 설정됨" }
else { Write-Host "[!!] keybindings.json 이 이미 있습니다. 아래 두 줄을 [ ] 안에 직접 추가하세요:`n$binds" }

Write-Host "`n완료. VS Code 를 완전히 종료한 뒤 Baekjoon-Algorithm.code-workspace 를 여세요."
