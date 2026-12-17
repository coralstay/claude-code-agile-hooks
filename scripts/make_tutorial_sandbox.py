#!/usr/bin/env python3
# ---
# title: make_tutorial_sandbox
# description: docs/tutorial.md 를 따라 카드 워크플로(서명 · 착수 · 테스트 먼저 · Done · push)를 연습할 일회용 샌드박스 저장소를 만드는 스크립트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-84
# created_date: '2026-12-11'
# updated_date: '2026-12-11'
# ---
# [왜] 처음 쓰는 사람은 훅이 언제 · 무엇을 · 왜 막는지 겪어 봐야 워크플로를 이해하는데, 진짜 저장소에서 처음 겪으면 위험하다(TASK-84).
# [동작] 입력: 만들 경로 → 처리: 비어 있지 않은 경로는 거부, git init(main) · backlog init(TUT) · 예제 소스와 테스트 · 프로젝트 설정 ·
#   To Do 카드 TUT-1(SOAP 계획 · AC 2 · 비즈니스 규칙 1 · DoD 1)을 draft → 승격으로 만들어 main 에 커밋 → 출력: 경로 · 다음 단계(서명 명령)
# [확인] scripts/test_make_tutorial_sandbox.py(실제 생성, 카드를 훅 코드로 검사, 첫 테스트 통과, 막힘 3장면 문구를 실제 훅 실행과 대조).
# [한계] backlog CLI · git · uvx 가 PATH 에 있어야 한다. 커밋은 사용자 git 설정(서명 포함)을 그대로 쓴다. Claude 세션은 띄우지 않는다.
"""Create a throwaway repo for docs/tutorial.md.

Usage: python3 scripts/make_tutorial_sandbox.py <path>
"""
import json
import os
import subprocess
import sys

BACKLOG = "backlog"

# docs/tutorial.md quotes these; the tests check them against real hook output.
QUOTES = {
    "plan": "계획 승인이 없습니다.",
    "test_first": "테스트 표식이 먼저 있어야 합니다(테스트 먼저, AC 단위 TDD).",
    "push": "가 아직 Done 상태가 아닙니다",
}

FILES = {
    "src/greet.py": 'def greet(name):\n    return f"안녕, {name}"\n',
    "tests/test_greet.py": (
        "from greet import greet\n\n\n"
        "def test_greet_says_hello():\n"
        '    assert greet("민수") == "안녕, 민수"\n'
    ),
    "pytest.ini": "[pytest]\npythonpath = src\n",
    ".gitignore": "__pycache__/\n",
    ".claude-code-agile-hooks.json": json.dumps({
        "testCommand": "uvx --with pytest pytest -q -p no:cacheprovider",
        "testFirst": {"sourceGlobs": ["src/**"], "testGlobs": ["tests/**"]},
    }, ensure_ascii=False, indent=2) + "\n",
}

TITLE = "greet 에 존칭 옵션 추가"
DESCRIPTION = """## 배경
튜토리얼 연습 카드. greet(name) 은 반말 인사만 한다. 존칭 인사를 고를 수 있게 한다.

## 비즈니스 규칙
- B1 (AC #1) 이름이 비어 있으면 ValueError 를 낸다
"""
PLAN = """### Subjective
튜토리얼(docs/tutorial.md) 연습 카드다. greet 에 존칭을 고르는 옵션을 더한다.

### Objective
- src/greet.py 의 greet(name) 은 "안녕, <이름>" 만 돌려준다.
- tests/test_greet.py 에 기존 동작 테스트 하나가 있다.

### Assessment
인자 하나를 더하는 작은 변경으로 착수 · 테스트 먼저 · Done · push 흐름을 겪는다.

### Plan
1. AC #1 · #2 · B1 테스트를 표식(TUT-1#1 · TUT-1#2 · TUT-1#B1)과 함께 먼저 쓴다.
2. src/greet.py 에 polite 인자를 더한다.
3. 테스트 통과를 확인하고 Done 으로 옮긴다."""
ACS = [
    'greet(name, polite=True) 는 "안녕하세요, <이름>님" 을 돌려준다',
    'greet(name) 은 지금처럼 "안녕, <이름>" 을 돌려준다(기본값 polite=False)',
]
DOD = "testCommand 통과 출력을 Notes 에 남긴다"


def run(*args, cwd):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout


def build(path):
    os.makedirs(path, exist_ok=True)
    run("git", "init", "-q", "-b", "main", cwd=path)  # ---- 1
    run(BACKLOG, "init", "agile-tutorial", "--defaults", "--integration-mode", "none", "--task-prefix", "TUT", cwd=path)
    run(BACKLOG, "config", "set", "remoteOperations", "false", cwd=path)
    run(BACKLOG, "config", "set", "autoOpenBrowser", "false", cwd=path)
    for rel, body in FILES.items():
        os.makedirs(os.path.dirname(os.path.join(path, rel)) or path, exist_ok=True)
        with open(os.path.join(path, rel), "w", encoding="utf-8") as f:
            f.write(body)
    created = run(BACKLOG, "draft", "create", TITLE, "-d", DESCRIPTION, "--plain", cwd=path)  # ---- 2
    draft = created.split("Created draft ")[1].split()[0]
    edit = [BACKLOG, "draft", "edit", draft, "--plan", PLAN, "--dod", DOD]
    for ac in ACS:
        edit += ["--ac", ac]
    run(*edit, cwd=path)
    run(BACKLOG, "draft", "promote", draft, cwd=path)
    run("git", "add", "-A", cwd=path)
    run("git", "commit", "-q", "-m", "chore: 튜토리얼 샌드박스 초기화 (TUT-1)", cwd=path)


def main(argv):
    if len(argv) != 1:
        print("usage: python3 scripts/make_tutorial_sandbox.py <경로>", file=sys.stderr)
        return 2
    path = os.path.abspath(os.path.expanduser(argv[0]))
    if os.path.exists(path) and os.listdir(path):  # ---- 3
        print(f"비어 있지 않습니다(아무것도 만들지 않음): {path}", file=sys.stderr)
        return 2
    try:
        build(path)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"샌드박스 만들기 실패: {e}", file=sys.stderr)
        return 1
    print(f"샌드박스: {path}")
    print("카드: TUT-1 (To Do) — docs/tutorial.md 를 따라가세요.")
    print("다음 단계 — 계획을 읽고, 사람이 자기 키로 계획 승인 서명을 남깁니다(Claude 는 서명하지 않습니다):")  # ---- 4
    print(f'  cd {path} && git commit --allow-empty -S -m "Plan-Approved: TUT-1"')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# ======== 노트 ========
# 1 원격 없는 main 저장소
#   설명: push 가 실제로 나가지 않도록 원격을 두지 않는다. 튜토리얼의 push 장면은 훅이 먼저 막는 것을 보는 용도다. backlog 의 원격 조회와 브라우저 자동 열기는 끈다.
#   관련: agent-orchestrator scripts/make-sandbox.sh(AO-33)
# 2 draft → 승격으로 카드를 만든다
#   설명: 실제 워크플로와 같은 순서(draft create → edit → promote)를 따른다. 카드는 SOAP 계획 · AC · DoD 와 '## 비즈니스 규칙' 형식을 갖춰 require_implementation_plan · require_test_first 검사를 통과한다.
#   관련: TASK-84 B2
# 3 비어 있지 않은 경로는 손대지 않음
#   설명: 사용자 작업을 덮지 않도록 파일이 하나라도 있으면 아무것도 만들지 않고 2 로 끝난다. 빈 디렉터리는 그대로 쓴다. 다시 만들려면 사람이 직접 지운다.
#   관련: TASK-84 B1
# 4 서명은 사람이 한다
#   설명: Plan-Approved 는 사람 키로 서명해야 통과한다. 스크립트는 명령만 안내한다. 서명을 건너뛰고 착수하는 것이 튜토리얼의 첫 번째 막힘 장면이다.
