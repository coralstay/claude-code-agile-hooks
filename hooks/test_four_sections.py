# ---
# title: test_four_sections
# description: 저장소의 모든 py · sh 소스 · 테스트 파일이 헤더 바로 아래 [왜] [동작] [확인] [한계] 4절을 주석으로만 갖는지 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-79
# created_date: '2026-12-04'
# updated_date: '2026-12-04'
# ---
# [왜] 파일을 열어도 왜 만들었고 어디까지 확인됐는지 몰라 카드와 커밋을 뒤져야 했다(2026-11-30 유저 결정,
#   source-header decision-1). 규칙(lint Q001)은 기본 경고라, 이 저장소에서 빠지면 바로 드러나게 고정한다.
# [동작] 준비: git ls-files 로 py · sh 파일 목록 → 실행: 헤더 뒤 줄을 읽어 4절 이름 · 순서를 보고, py 는
#   ast.parse · sh 는 bash -n 으로 주석을 단 뒤에도 문법이 그대로인지 본다 → 단언: 빠진 파일 · 깨진 파일이 없다
# [확인] 이 파일 자체. TASK-79 에서 처음 4 failed 를 보고 4절을 단 뒤 통과(카드 Notes).
# [한계] 4절이 있는지 · 순서와 문법만 본다. 코드 줄이 그대로인지는 TASK-79 때 ast.dump 비교로 한 번
#   확인했고(카드 Notes) 이 테스트로 고정하지 않는다 — 이후의 정상 코드 변경을 막지 않으려고. 내용이 사실인지는
#   사람이 카드 근거로 확인한다.
# TASK-79: 주석 4절 적용 — 소스 · 테스트 파일에 [왜] [동작] [확인] [한계]
import ast
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAGS = ["왜", "동작", "확인", "한계"]
TAG_RE = re.compile(r"^# \[([^\]]+)\]")


def tracked_sources():
    out = subprocess.run(["git", "-C", ROOT, "ls-files", "*.py", "*.sh"], capture_output=True, text=True, check=True)
    return [p for p in out.stdout.split() if p]


def sections_after_header(text):
    """헤더 바로 뒤에 이어지는 `# [이름]` 절 이름들. 이어지는 줄은 `#   `. 헤더가 없으면 []."""
    lines = text.split("\n")
    start = 1 if lines and lines[0].startswith("#!") else 0
    if start >= len(lines) or lines[start] != "# ---":
        return []
    end = lines.index("# ---", start + 1)
    tags = []
    for line in lines[end + 1:]:
        m = TAG_RE.match(line)
        if m:
            tags.append(m.group(1))
        elif not (tags and line.startswith("#   ")):
            break
    return tags


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


# == AC/DoD ==


def test_every_source_and_test_has_the_four_sections():
    """TASK-79#1 TASK-79#B1 tracked py · sh files carry [왜] [동작] [확인] [한계] right after the header, in order."""
    missing = [rel for rel in tracked_sources() if sections_after_header(read(rel))[:4] != TAGS]
    assert missing == []


def test_comments_did_not_break_the_code():
    """TASK-79#2 TASK-79#B2 after adding the sections every py file still parses and every sh file passes bash -n."""
    broken = []
    for rel in tracked_sources():
        if rel.endswith(".py"):
            try:
                ast.parse(read(rel))
            except SyntaxError:
                broken.append(rel)
        elif subprocess.run(["bash", "-n", os.path.join(ROOT, rel)], capture_output=True).returncode != 0:
            broken.append(rel)
    assert broken == []


def test_backlog_commit_scope_markers_run_in_order():
    """TASK-79#3 hooks/backlog_commit_scope.py line-end markers run 1..n top to bottom and match the notes 1:1."""
    text = read("hooks/backlog_commit_scope.py")
    body, _, notes = text.rpartition("\n# ======== 노트 ========\n")
    marks = [int(n) for n in re.findall(r"# ---- (\d+)[ \t]*$", body, re.MULTILINE)]
    entries = [int(n) for n in re.findall(r"^# (\d+) \S", notes, re.MULTILINE)]
    assert marks == list(range(1, len(marks) + 1))
    assert entries == marks


def test_this_check_is_a_test_with_markers():
    """TASK-79#4 TASK-79#D1 TASK-79#D2 this file is the check: it lists every tracked source and the card keeps the outputs."""
    assert "hooks/test_four_sections.py" in tracked_sources()
    card = [n for n in os.listdir(os.path.join(ROOT, "backlog", "tasks")) if n.startswith("task-79 - ")]
    text = read(os.path.join("backlog", "tasks", card[0]))
    assert "lint --strict" in text
    assert "미검증" in text


# == Coverage ==


def test_sections_after_header_without_header():
    assert sections_after_header("print(1)\n") == []


def test_sections_after_header_with_shebang_and_continuation():
    text = "#!/bin/sh\n# ---\n# title: x\n# ---\n# [왜] a\n#   b\n# [동작] c\nx=1\n"
    assert sections_after_header(text) == ["왜", "동작"]
    assert sections_after_header("# ---\n# ---\n# [왜] a\n#  bad\n") == ["왜"]
