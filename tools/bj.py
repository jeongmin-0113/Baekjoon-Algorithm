"""백준(BOJ) C++ 풀이 도우미.

  bj new  <번호>          문제 제목/제한/예제를 받아와 solutions/에 템플릿 생성 후 VS Code로 열기
                          파일 이름: [BOJ 번호] 제목 (날짜).cpp — 같은 날이면 그 파일을 다시 열고,
                          다른 날 다시 풀면 새 날짜 파일을 만듦
  bj test [번호|파일]     컴파일 후 예제(.tests/<번호>/*.in)로 채점  (생략 시 가장 최근 수정한 풀이)
  bj run  [번호|파일]     컴파일 후 직접 입력으로 실행 (Ctrl+Z, Enter 로 입력 종료)
  bj done [번호|파일] [--push]   풀이를 커밋 (옵션: push)
  bj debug-prep [파일]   디버그 빌드 + 첫 예제를 build/debug.in 으로 복사 (VS Code F5 용)

직접 만든 테스트는 .tests/<번호>/ 에 이름.in / 이름.out 으로 넣으면 같이 채점됩니다
(.out 이 없으면 출력만 보여줌).
"""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOL = ROOT / "solutions"
TESTS = ROOT / ".tests"
BUILD = ROOT / "build"
TEMPLATE = ROOT / "tools" / "template.cpp"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
CXXFLAGS = ["-std=c++17", "-O2", "-Wall", "-DLOCAL",
            "-Wl,--stack,268435456"]  # 윈도우 기본 스택(1MB)은 재귀 DFS에서 터지므로 256MB로

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8")
    except Exception:
        pass

G, R, Y, C, B, X = ("\033[32m", "\033[31m", "\033[33m", "\033[36m", "\033[1m", "\033[0m")


def die(msg):
    print(f"{R}{msg}{X}")
    sys.exit(1)


# ---------------------------------------------------------------- 문제 찾기
def find_solution(arg=None):
    """번호/경로/None(가장 최근 수정) -> (번호, 경로)"""
    if arg:
        p = Path(arg)
        if p.suffix == ".cpp" and p.exists():
            m = re.search(r"\[BOJ (\d+)\]", p.name) or re.search(r"(\d+)", p.name)
            if not m:
                die(f"파일 이름에서 문제 번호를 찾을 수 없음: {p.name}")
            return m.group(1), p.resolve()
        if not arg.isdigit():
            die(f"문제 번호나 .cpp 파일을 주세요: {arg}")
        files = sorted((f for f in SOL.glob("*.cpp") if f.name.startswith(f"[BOJ {arg}]")),
                       key=lambda f: f.stat().st_mtime, reverse=True)
        if files:  # 같은 번호 풀이가 여러 개면 가장 최근 수정한 것
            return arg, files[0]
        die(f"{arg}번 풀이가 없습니다. 먼저: bj new {arg}")
    files = sorted(SOL.glob("*.cpp"), key=lambda f: f.stat().st_mtime, reverse=True)
    if not files:
        die("solutions/ 에 풀이가 없습니다. 먼저: bj new <번호>")
    return find_solution(str(files[0]))


# ---------------------------------------------------------------- new
def fetch_problem(num):
    req = urllib.request.Request(f"https://www.acmicpc.net/problem/{num}",
                                 headers={"User-Agent": UA, "Accept-Language": "ko"})
    with urllib.request.urlopen(req, timeout=10) as r:
        page = r.read().decode("utf-8")
    title = re.search(r'id="problem_title">(.*?)</span>', page, re.S)
    if not title:
        raise RuntimeError("문제 페이지 파싱 실패")
    info = re.search(r'id="problem-info".*?<tbody><tr><td>(.*?)</td><td>(.*?)</td>', page, re.S)
    clean = lambda s: html.unescape(re.sub(r"<.*?>", "", s)).strip()
    samples = {}
    for kind, idx, body in re.findall(
            r'<pre[^>]*id="sample-(input|output)-(\d+)"[^>]*>(.*?)</pre>', page, re.S):
        samples.setdefault(idx, {})[kind] = html.unescape(re.sub(r"<.*?>", "", body))
    return {
        "title": clean(title.group(1)),
        "time": clean(info.group(1)) if info else "?",
        "memory": clean(info.group(2)) if info else "?",
        "samples": samples,
    }


def safe_name(s):
    return re.sub(r'[<>:"/\\|?*]', "_", s).strip(" .")


def cmd_new(args):
    if not args or not args[0].isdigit():
        die("사용법: bj new <문제번호>")
    num = args[0]
    SOL.mkdir(exist_ok=True)
    suffix = f" ({date.today().isoformat()}).cpp"
    existing = [f for f in SOL.glob("*.cpp")
                if f.name.startswith(f"[BOJ {num}]") and f.name.endswith(suffix)]
    if existing:
        print(f"{Y}이미 있는 풀이를 엽니다: {existing[0].name}{X}")
        open_in_code(existing[0])
        return

    try:
        p = fetch_problem(num)
    except Exception as e:
        print(f"{Y}문제 정보를 가져오지 못했습니다 ({e}). 제목 없이 생성합니다.{X}")
        p = {"title": "", "time": "?", "memory": "?", "samples": {}}

    name = f"[BOJ {num}] {safe_name(p['title'])}".rstrip() + suffix
    path = SOL / name
    tpl = TEMPLATE.read_text(encoding="utf-8")
    path.write_text(tpl.format(num=num, title=p["title"], time=p["time"],
                               memory=p["memory"], date=date.today().isoformat()),
                    encoding="utf-8")

    tdir = TESTS / num
    tdir.mkdir(parents=True, exist_ok=True)
    for idx, s in sorted(p["samples"].items(), key=lambda kv: int(kv[0])):
        if "input" in s:
            (tdir / f"{idx}.in").write_text(s["input"], encoding="utf-8")
        if "output" in s:
            (tdir / f"{idx}.out").write_text(s["output"], encoding="utf-8")
    (tdir / "meta.json").write_text(json.dumps(
        {"title": p["title"], "time": p["time"], "memory": p["memory"]},
        ensure_ascii=False), encoding="utf-8")

    print(f"{G}생성: solutions/{name}{X}  ({p['time']}, {p['memory']}, 예제 {len(p['samples'])}개)")
    open_in_code(path)


def open_in_code(path):
    code = shutil.which("code")
    if code:
        subprocess.run([code, "-r", str(path)], shell=os.name == "nt")


# ---------------------------------------------------------------- build
def compile_src(src, num, debug=False):
    BUILD.mkdir(exist_ok=True)
    tag = f"{num}_{hashlib.md5(src.name.encode()).hexdigest()[:6]}"  # 같은 번호의 다른 풀이와 안 섞이게
    exe = BUILD / (f"{tag}_debug.exe" if debug else f"{tag}.exe")
    if not debug and exe.exists() and exe.stat().st_mtime > src.stat().st_mtime:
        return exe
    gxx = shutil.which("g++")
    if not gxx:
        die("g++ 를 찾을 수 없습니다. (터미널/VS Code 를 재시작해 PATH 를 새로 읽어보세요)")
    flags = CXXFLAGS if not debug else ["-std=c++17", "-g", "-O0", "-Wall", "-DLOCAL",
                                        "-Wl,--stack,268435456"]
    print(f"{C}컴파일 중... {src.name}{X}")
    r = subprocess.run([gxx, *flags, str(src), "-o", str(exe)])
    if r.returncode != 0:
        die("컴파일 에러")
    return exe


def norm(s):
    lines = [ln.rstrip() for ln in s.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def time_limit(num):
    try:
        meta = json.loads((TESTS / num / "meta.json").read_text(encoding="utf-8"))
        return float(re.match(r"[\d.]+", meta["time"]).group())
    except Exception:
        return 2.0


def cmd_test(args):
    num, src = find_solution(args[0] if args else None)
    exe = compile_src(src, num)
    tdir = TESTS / num
    cases = sorted(tdir.glob("*.in"), key=lambda f: (not f.stem.isdigit(), f.stem.zfill(5))) \
        if tdir.exists() else []
    if not cases:
        die(f"예제가 없습니다. .tests/{num}/1.in, 1.out 을 만들어 주세요.")

    tl = time_limit(num)
    timeout = max(5.0, tl * 3)
    print(f"{B}[BOJ {num}] 예제 {len(cases)}개 채점 (시간 제한 {tl:g}초){X}")
    passed = 0
    for f in cases:
        inp = f.read_text(encoding="utf-8")
        outf = f.with_suffix(".out")
        t0 = time.perf_counter()
        try:
            r = subprocess.run([str(exe)], input=inp.encode(), capture_output=True,
                               timeout=timeout)
        except subprocess.TimeoutExpired:
            print(f"  {f.stem:>4}: {R}TLE{X} (>{timeout:g}s)")
            continue
        dt = time.perf_counter() - t0
        got = r.stdout.decode("utf-8", "replace")
        tm = f"{dt * 1000:6.0f}ms" + (f" {Y}(제한 초과?){X}" if dt > tl else "")
        if r.returncode != 0:
            print(f"  {f.stem:>4}: {R}RE{X} (exit {r.returncode:#x}) {tm}")
            if r.stderr:
                print(r.stderr.decode("utf-8", "replace").rstrip())
            continue
        if not outf.exists():
            print(f"  {f.stem:>4}: {C}출력{X} {tm}\n{got.rstrip()}")
            passed += 1
            continue
        if norm(got) == norm(outf.read_text(encoding="utf-8")):
            print(f"  {f.stem:>4}: {G}AC{X} {tm}")
            passed += 1
        else:
            print(f"  {f.stem:>4}: {R}WA{X} {tm}")
            print(f"{Y}--- 입력 ---{X}\n{inp.rstrip()}")
            print(f"{Y}--- 기대 ---{X}\n{outf.read_text(encoding='utf-8').rstrip()}")
            print(f"{Y}--- 출력 ---{X}\n{got.rstrip()}")
        if r.stderr:  # cerr 디버그 출력
            print(f"{C}  [stderr]{X} " + r.stderr.decode("utf-8", "replace").rstrip())
    ok = passed == len(cases)
    print(f"{G if ok else R}{B}{passed}/{len(cases)} 통과{X}")
    sys.exit(0 if ok else 1)


def cmd_run(args):
    num, src = find_solution(args[0] if args else None)
    exe = compile_src(src, num)
    print(f"{C}입력하세요 (끝내려면 Ctrl+Z 후 Enter):{X}")
    sys.exit(subprocess.run([str(exe)]).returncode)


def cmd_debug_prep(args):
    num, src = find_solution(args[0] if args else None)
    shutil.copy(compile_src(src, num, debug=True), BUILD / "debug.exe")
    first = sorted((TESTS / num).glob("*.in")) if (TESTS / num).exists() else []
    (BUILD / "debug.in").write_text(first[0].read_text(encoding="utf-8") if first else "",
                                    encoding="utf-8")


# ---------------------------------------------------------------- done
def git(*a, check=True):
    return subprocess.run(["git", "-C", str(ROOT), *a], check=check)


def cmd_done(args):
    push = "--push" in args
    args = [a for a in args if a != "--push"]
    num, src = find_solution(args[0] if args else None)
    rel = src.relative_to(ROOT).as_posix()
    git("add", "--", rel)
    msg = src.stem  # "[BOJ 1000] A+B"
    r = git("commit", "-m", msg, "--", rel, check=False)
    if r.returncode != 0:
        die("커밋할 변경이 없거나 커밋에 실패했습니다.")
    print(f"{G}커밋: {msg}{X}")
    if push:
        git("push")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    {"new": cmd_new, "test": cmd_test, "t": cmd_test, "run": cmd_run,
     "done": cmd_done, "debug-prep": cmd_debug_prep}.get(
        cmd, lambda _: die(f"알 수 없는 명령: {cmd}  (bj help)"))(args)


if __name__ == "__main__":
    main()
