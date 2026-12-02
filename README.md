# Baekjoon-Algorithm
백준에서 풀었던 문제들을 아카이빙한 리포지터리입니다.

- 2021년 11월 16일 리포지터리 생성
- 2022년 3월 22일 ~ 2022년 7월 15일까지 115일 알고리즘 챌린지 진행 (총 124문제 해결, solved.ac 티어 실버 5 --> 골드 4로 2단계 상승)
- 2026년 12월 코딩테스트 대비 재개 — VS Code + C++ 풀이 환경 구축

## 폴더 구조
| 경로 | 내용 |
|---|---|
| `archive/` | 2021 ~ 2023년에 풀었던 문제 (C++ / Python) |
| `solutions/` | 2026년 12월부터 푸는 문제 — `[BOJ 번호] 제목 (날짜).cpp` |
| `tools/` | 풀이 도우미 스크립트 (`bj.py`), 템플릿 |

## 풀이 흐름 (VS Code)
### 새 컴퓨터에서 처음 설정
```powershell
git clone https://github.com/jeongmin-0113/Baekjoon-Algorithm.git
cd Baekjoon-Algorithm
powershell -ExecutionPolicy Bypass -File .\setup.ps1   # g++/gdb, Python, C/C++ 확장 설치
```
그다음 VS Code 를 완전히 종료하고 `Baekjoon-Algorithm.code-workspace` 를 엽니다.

### 사용법

| 단계 | VS Code | 터미널 |
|---|---|---|
| 1. 새 문제 | **`Ctrl+Alt+N`** (또는 Run Task → **BOJ: 새 문제**) | `.\bj new 1000` |
| 2. 예제 채점 | 풀이 파일에서 **`Ctrl+Shift+B`** | `.\bj test` |
| 3. 직접 입력 실행 | **`Ctrl+Alt+R`** (또는 Run Task → **BOJ: 직접 입력으로 실행**) | `.\bj run` |
| 4. 디버깅 | **`F5`** (첫 번째 예제가 stdin 으로 들어감) | |
| 5. 커밋 | Run Task → **BOJ: 커밋** | `.\bj done` (`--push` 로 push 까지) |

- `bj new` 는 백준에서 제목·시간/메모리 제한·예제를 가져와 템플릿을 만들고, 예제는 `.tests/<번호>/` 에 저장합니다 (git 에 안 올라감).
- 반례를 직접 추가하려면 `.tests/<번호>/my1.in`, `my1.out` 을 만들면 같이 채점됩니다. `.out` 이 없으면 출력만 보여줍니다.
- 번호를 생략하면 가장 최근에 수정한 풀이가 대상입니다.
- 같은 문제를 다른 날 다시 풀면 `bj new` 가 새 날짜 파일을 만듭니다 (같은 날이면 그 파일을 다시 엶). 번호로 지정하면 그 문제의 가장 최근 수정 파일이 대상입니다.
- 템플릿에는 문제 정보 주석만 있고 `#include` 등은 직접 씁니다.
- 로컬 빌드는 `-DLOCAL` 이 켜져 있고 스택을 256MB 로 잡아서 깊은 재귀 DFS 도 백준처럼 돌아갑니다. `cerr` 출력은 채점에 섞이지 않고 따로 보입니다.
