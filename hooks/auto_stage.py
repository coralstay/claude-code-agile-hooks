#!/usr/bin/env python3
# ---
# title: auto_stage
# description: Claude가 수정한 파일을 PostToolUse에서 자동으로 git add 하는 훅
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# upstream: https://github.com/karanb192/claude-code-hooks
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] Claude 가 고친 파일이 git status 에서 다른 변경과 섞여 무엇을 건드렸는지 알기 어려웠다. karanb192/claude-code-hooks 의 auto-stage
#   플러그인(MIT)을 옮겨 왔다.
# [동작] 입력: PostToolUse(Edit|Write) 페이로드의 파일 경로 → 처리: 그 파일이 속한 git 저장소를 찾아 git add → 출력: 없음(항상 exit 0). 저장소 밖 파일은
#   조용히 건너뛴다.
# [확인] hooks/test_auto_stage.py 8개, 커버리지 100% 게이트(pyproject fail_under=100).
# [한계] Claude 가 고친 파일만 stage 한다 — 고친 파일 전체를 넣으므로 일부만 커밋하려면 사람이 직접 reset 해야 한다(2026-11 작업 중 다른 카드 커밋에 섞여 들어간 적이
#   있다).
"""PostToolUse (matcher: Edit|Write)
Automatically `git add` files Claude modifies, so `git status` always shows
exactly what Claude touched. Ported from karanb192/claude-code-hooks'
auto-stage plugin (MIT license).

Silently does nothing outside a git repo, or for a file that isn't inside
one (e.g. editing something under /tmp).

Fully self-contained: no imports from any other file in this repo."""

import json
import os
import subprocess
import sys


def git_toplevel(path):
    directory = path if os.path.isdir(path) else os.path.dirname(path)
    result = subprocess.run(
        ["git", "-C", directory, "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def stage_file(path):
    toplevel = git_toplevel(path)
    if not toplevel:
        return False
    result = subprocess.run(["git", "-C", toplevel, "add", "--", path], capture_output=True, text=True)  # ---- 1
    return result.returncode == 0


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    if data.get("tool_name") not in ("Edit", "Write"):
        sys.exit(0)

    path = (data.get("tool_input") or {}).get("file_path", "")
    if path and os.path.isfile(path):
        stage_file(path)

    sys.exit(0)  # ---- 2


if __name__ == "__main__":
    main()


# ======== 노트 ========
# 1 파일 하나만 stage
#   설명: `git add -A`가 아니라 `--` 뒤에 Edit/Write가 건드린 경로 하나만 넘긴다. 그래서 `git status`에는 Claude가 만진 파일만 나타난다.
#   개념: `--`는 뒤따르는 인자를 옵션이 아닌 경로로 고정한다
# 2 훅은 절대 실패하지 않는다
#   설명: JSON이 깨졌거나 도구가 Edit/Write가 아니거나 stage에 실패해도 항상 exit 0이다. PostToolUse 훅이라 작업을 막을 수단이 아니며, stage 실패가 세션을 방해해선 안 된다.
