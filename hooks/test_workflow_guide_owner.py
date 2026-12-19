# ---
# title: test_workflow_guide_owner
# description: 워크플로 안내문과 README에 저장소별 담당 규칙(남의 담당 저장소는 draft 만 남기고 읽기만)이 담당 표 복사 없이 있는지 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-80
# created_date: '2026-11-26'
# updated_date: '2026-12-19'
# ---
# [왜] 저장소를 에이전트별로 나눈 뒤 Claude 가 남의 담당 저장소를 고칠 수 있었다(TASK-78). 2026-12-08 유저가 '남의 담당 저장소에는
#   draft 만 남기고 읽기만'으로 정했다(decision-25 유저 확정 절, TASK-80) — 안내문과 README 가 그 규칙을 일관되게 담아야 한다.
# [동작] 준비: 안내문 · README 텍스트 → 실행: 문구 · 줄 수 검사 → 단언: workspace owner 명령 · 'draft 만 · 읽기만' 규칙이 있고,
#   수정 허용(Weak Code Ownership) 문구가 없으며 담당 표를 옮겨 적지 않았다
# [확인] 이 파일 자체 — 테스트 6개. 2026-12-09 전체 스위트 통과(TASK-80 Notes).
# [한계] 안내만 검사한다 — 남의 담당 저장소 편집을 훅으로 막지는 않는다.
# TASK-78: 워크플로 안내문에 저장소별 담당 규칙 한 줄 — Claude 담당이 아닌 저장소는 편집하지 않는다
# TASK-80: 담당 규칙을 '남의 담당 저장소에는 draft 만 남기고 코드는 읽기만'으로 맞춘다(2026-12-08 유저 확정)
#
# The owner table lives in dev-toolchain workspace/repos.tsv (decision-25).
# The guide and README only point at the lookup command, so these tests check
# the rule's wording and that no repository row was copied into the guide.
import os

import session_start as ss

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HOOKS_DIR)
GUIDE = os.path.join(HOOKS_DIR, "workflow_guide.md")
README = os.path.join(REPO_ROOT, "README.md")
DETAIL_GUIDE = os.path.join(REPO_ROOT, "docs", "GUIDE.md")
MAX_GUIDE_LINES = 30

OWNER_COMMAND = "`dev-toolchain workspace owner <경로>`"
# Stems shared by the guide (한다) and README (합니다).
OWNER_RULE_PHRASES = (
    "저장소마다 담당 에이전트",
    "`claude`",
    "draft 만",
    "읽기만",
    "`unknown`",
)
# Wording of the 2026-12-08 Weak Code Ownership revision the user replaced (TASK-80).
EDIT_ALLOWED_PHRASES = ("Weak Code Ownership", "수정 · 커밋할 수 있", "`git worktree`")
# Repositories owned by someone other than this Claude session - if any of
# them shows up in the guide, the table was copied instead of pointed at.
OTHER_OWNERS_REPOS = (
    "central-docs-collector",
    "omnivim",
    "freeride",
    "handcrafted-python",
    "doctree",
    "ebpf-wire-to-code-tracer",
    "toy-project",
)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def guide_body():
    return ss.strip_frontmatter(read(GUIDE))


# == AC/DoD ==


def test_guide_states_the_owner_rule():
    """TASK-78#1 TASK-80#1: the guide names the lookup command, says a repo not
    owned by claude only gets a draft and is otherwise only read, and that
    unknown means asking."""
    body = guide_body()
    assert OWNER_COMMAND in body
    for phrase in OWNER_RULE_PHRASES:
        assert phrase in body, phrase
    line = next(l for l in body.splitlines() if OWNER_COMMAND in l)
    assert "유저에게 묻" in line


def test_guide_points_at_the_command_not_the_table():
    """TASK-78#1 TASK-78#B1 TASK-80#B1: no repository of another owner and no repos.tsv
    row is copied into the guide - repos.tsv stays the single source."""
    body = guide_body()
    for repo in OTHER_OWNERS_REPOS:
        assert repo not in body, repo
    assert "\tantigravity" not in body
    assert "\tclaude-other" not in body


def test_guide_keeps_its_line_cap():
    """TASK-78#1 TASK-78#B2 TASK-80#B2: the new line does not push the guide over 30 lines."""
    assert 0 < len(guide_body().splitlines()) <= MAX_GUIDE_LINES


def test_readme_carries_the_same_owner_rule():
    """TASK-78#2 TASK-80#2: docs/GUIDE.md (linked from README) has the same command and rule,
    plus where the owner table lives."""
    assert "(docs/GUIDE.md)" in read(README)
    detail = read(DETAIL_GUIDE)
    assert OWNER_COMMAND in detail
    for phrase in OWNER_RULE_PHRASES:
        assert phrase in detail, phrase
    assert "repos.tsv" in detail
    assert "decision-25" in detail


def test_edit_allowed_wording_is_gone():
    """TASK-80#1 TASK-80#2: the replaced Weak Code Ownership wording (edit other
    agents' repos in a worktree) is in neither the guide, README, nor docs/GUIDE.md."""
    body, readme, detail = guide_body(), read(README), read(DETAIL_GUIDE)
    for phrase in EDIT_ALLOWED_PHRASES:
        assert phrase not in body, phrase
        assert phrase not in readme, phrase
        assert phrase not in detail, phrase


def test_card_records_outputs():
    """TASK-80#D1 TASK-80#D2: the card notes hold the coverage / lint output, and
    once the card is Done also the manual new-session check (it can only be
    recorded after the user installs, so it is required at Done)."""
    tasks = os.path.join(REPO_ROOT, "backlog", "tasks")
    name = next(n for n in os.listdir(tasks) if n.startswith("task-80 - "))
    text = read(os.path.join(tasks, name))
    assert "passed" in text
    assert "lint --strict" in text
    if "\nstatus: Done\n" in text:
        assert "- 증거: TASK-80#D2" in text


# == Coverage ==
