# ---
# title: test_make_tutorial_sandbox
# description: 튜토리얼 샌드박스가 카드 워크플로를 연습할 저장소를 만들고, docs/tutorial.md 의 막힘 장면 인용이 실제 훅 출력과 맞는지 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-84
# created_date: '2026-12-11'
# updated_date: '2026-12-19'
# ---
# [왜] 처음 쓰는 사람이 따라 할 샌드박스와 문서가 실제 훅 동작과 어긋나면 튜토리얼이 오히려 혼란을 만든다(TASK-84).
#   카드 형식 · 첫 테스트 통과 · 막힘 메시지를 훅 코드와 실제 실행으로 고정한다.
# [동작] 준비: 가짜 HOME(사람 키 지문 목록) · GIT_CONFIG_GLOBAL(서명 끔) · tmp 경로 → 실행: make_tutorial_sandbox.main, 샌드박스에서
#   testCommand, 훅 3개를 가짜 PreToolUse 입력으로 실행 → 단언: 저장소 · 카드 형식 · 첫 테스트 통과 · 기존 경로 거부 · 문서 순서 · 인용 대조
# [확인] 이 파일 자체. TASK-84 에서 처음 실패를 본 뒤 통과(카드 Notes).
# [한계] backlog CLI · uv 가 없으면 건너뛴다. Claude 세션 자체는 띄우지 않는다 — 훅을 직접 불러 막힘 문구만 대조한다.
# TASK-84: 처음 쓰는 사용자 D — 튜토리얼 샌드박스 + docs/tutorial.md
import importlib.util
import json
import os
import shutil
import subprocess
import sys

import pytest

import make_tutorial_sandbox as mts

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPTS)
HOOKS = os.path.join(REPO, "hooks")
TUTORIAL = os.path.join(REPO, "docs", "tutorial.md")
FAKE_FINGERPRINT = "SHA256:" + "A" * 43

FAKE_BACKLOG_SCRIPT = """#!{python}
import json, os, sys

cwd = os.getcwd()
state_path = os.path.join(cwd, "backlog", ".fake_state.json")


def save_state(state):
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)


def load_state():
    with open(state_path, encoding="utf-8") as f:
        return json.load(f)


def write_card(state, subdir, card_id):
    os.makedirs(os.path.join(cwd, "backlog", subdir), exist_ok=True)
    ac_lines = "\\n".join(f"- [ ] #{{i}} {{t}}" for i, t in enumerate(state["acs"], 1))
    dod_lines = "\\n".join(f"- [ ] #{{i}} {{t}}" for i, t in enumerate(state["dods"], 1))
    body = (
        f"---\\n"
        f"id: {{card_id}}\\n"
        f"title: {{state['title']}}\\n"
        f"status: {{state['status']}}\\n"
        f"---\\n\\n"
        f"## Description\\n\\n<!-- SECTION:DESCRIPTION:BEGIN -->\\n{{state['description']}}\\n<!-- SECTION:DESCRIPTION:END -->\\n\\n"
        f"## Acceptance Criteria\\n<!-- AC:BEGIN -->\\n{{ac_lines}}\\n<!-- AC:END -->\\n\\n"
        f"## Definition of Done\\n<!-- DOD:BEGIN -->\\n{{dod_lines}}\\n<!-- DOD:END -->\\n\\n"
        f"## Implementation Plan\\n\\n<!-- SECTION:PLAN:BEGIN -->\\n{{state['plan']}}\\n<!-- SECTION:PLAN:END -->\\n"
    )
    path = os.path.join(cwd, "backlog", subdir, f"{{card_id.lower()}} - tutorial.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    return path


args = sys.argv[1:]
if args[:1] == ["init"]:
    os.makedirs(os.path.join(cwd, "backlog", "drafts"), exist_ok=True)
    os.makedirs(os.path.join(cwd, "backlog", "tasks"), exist_ok=True)
    with open(os.path.join(cwd, "backlog", "config.yml"), "w", encoding="utf-8") as f:
        f.write("project_name: agile-tutorial\\ntask_prefix: TUT\\n")
    sys.exit(0)
if args[:2] == ["config", "set"]:
    sys.exit(0)
if args[:2] == ["draft", "create"]:
    title = args[2]
    desc = args[args.index("-d") + 1] if "-d" in args else ""
    state = {{"title": title, "description": desc, "plan": "", "acs": [], "dods": [], "status": "Draft"}}
    save_state(state)
    write_card(state, "drafts", "DRAFT-1")
    print("Created draft DRAFT-1")
    sys.exit(0)
if args[:2] == ["draft", "edit"]:
    state = load_state()
    i = 3
    while i < len(args):
        if args[i] == "--plan":
            state["plan"] = args[i + 1]; i += 2
        elif args[i] == "--dod":
            state["dods"].append(args[i + 1]); i += 2
        elif args[i] == "--ac":
            state["acs"].append(args[i + 1]); i += 2
        else:
            i += 1
    save_state(state)
    write_card(state, "drafts", "DRAFT-1")
    sys.exit(0)
if args[:2] == ["draft", "promote"]:
    state = load_state()
    state["status"] = "To Do"
    save_state(state)
    draft_file = os.path.join(cwd, "backlog", "drafts", "draft-1 - tutorial.md")
    if os.path.exists(draft_file):
        os.remove(draft_file)
    write_card(state, "tasks", "TUT-1")
    sys.exit(0)
if args[:2] == ["task", "view"]:
    state = load_state()
    if "--json" in args:
        print(json.dumps({{"id": "TUT-1", "title": state["title"], "status": state["status"]}}, ensure_ascii=False))
        sys.exit(0)
    sep = "-" * 50
    ac_lines = "\\n".join(f"- [ ] #{{i}} {{t}}" for i, t in enumerate(state["acs"], 1))
    dod_lines = "\\n".join(f"- [ ] #{{i}} {{t}}" for i, t in enumerate(state["dods"], 1))
    print(
        f"Task TUT-1 - {{state['title']}}\\n"
        f"Status: {{state['status']}}\\n\\n"
        f"Description:\\n{{sep}}\\n{{state['description']}}\\n\\n"
        f"Acceptance Criteria:\\n{{sep}}\\n{{ac_lines}}\\n\\n"
        f"Definition of Done:\\n{{sep}}\\n{{dod_lines}}\\n\\n"
        f"Implementation Plan:\\n{{sep}}\\n{{state['plan']}}\\n"
    )
    sys.exit(0)
if args[:2] == ["task", "edit"]:
    state = load_state()
    if "-s" in args:
        state["status"] = args[args.index("-s") + 1]
    save_state(state)
    write_card(state, "tasks", "TUT-1")
    sys.exit(0)
sys.exit(1)
"""


def load_hook(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HOOKS, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def env(tmp_path, monkeypatch):
    orig_home = os.path.expanduser("~")
    home = tmp_path / "home"
    signers = home / ".claude" / "hooks" / "claude-code-agile-hooks"
    signers.mkdir(parents=True)
    (signers / "human-signers").write_text(FAKE_FINGERPRINT + "\n")
    orig_tv = os.path.join(orig_home, ".tool-versions")
    if os.path.isfile(orig_tv):
        shutil.copy2(orig_tv, home / ".tool-versions")
    gitconfig = tmp_path / "gitconfig"
    gitconfig.write_text("[user]\n\tname = tutorial\n\temail = tutorial@example.invalid\n"
                         "[commit]\n\tgpgsign = false\n[init]\n\tdefaultBranch = main\n")
    env_vars = {
        "HOME": str(home),
        "GIT_CONFIG_GLOBAL": str(gitconfig),
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    if not shutil.which("backlog"):
        fake_bin = tmp_path / "fakebin"
        fake_bin.mkdir()
        shim = fake_bin / "backlog"
        shim.write_text(FAKE_BACKLOG_SCRIPT.format(python=sys.executable), encoding="utf-8")
        shim.chmod(0o755)
        env_vars["PATH"] = str(fake_bin) + os.pathsep + os.environ.get("PATH", "")
    orig_asdf = os.environ.get("ASDF_DATA_DIR") or os.path.join(orig_home, ".asdf")
    if os.path.isdir(orig_asdf):
        env_vars["ASDF_DATA_DIR"] = orig_asdf
    orig_uv_cache = os.environ.get("UV_CACHE_DIR") or os.path.join(orig_home, ".cache", "uv")
    if os.path.isdir(orig_uv_cache):
        env_vars["UV_CACHE_DIR"] = orig_uv_cache
        env_vars["UV_OFFLINE"] = "1"
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    for var in ("GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS"):
        monkeypatch.delenv(var, raising=False)
    return tmp_path


@pytest.fixture
def sandbox(env, capsys):
    path = env / "tutorial"
    assert mts.main([str(path)]) == 0
    return path, capsys.readouterr().out


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, check=True).stdout.strip()


def card_text(path):
    tasks = path / "backlog" / "tasks"
    (name,) = os.listdir(tasks)
    return (tasks / name).read_text(encoding="utf-8")


def installed_hooks(tmp):
    """Copy hooks/*.py next to a human-signers file, like an install — the plan hook reads the list beside itself."""
    target = tmp / "installed-hooks"
    target.mkdir()
    for name in os.listdir(HOOKS):
        if name.endswith(".py"):
            shutil.copy(os.path.join(HOOKS, name), target / name)
    (target / "human-signers").write_text(FAKE_FINGERPRINT + "\n")
    return target


def run_hook(hooks, name, cwd, command):
    payload = {"cwd": str(cwd), "tool_name": "Bash", "tool_input": {"command": command}}
    res = subprocess.run([sys.executable, str(hooks / (name + ".py"))], input=json.dumps(payload),
                         capture_output=True, text=True, cwd=str(cwd))
    return res.returncode, res.stderr + res.stdout


def tutorial():
    with open(TUTORIAL, encoding="utf-8") as f:
        return f.read()


# == AC/DoD ==


def test_sandbox_is_a_committed_backlog_repo_with_one_todo_card(sandbox):
    """TASK-84#1 a remote-less git repo on main with backlog, example source/test, config and one To Do card, all committed; prints the Plan-Approved command."""
    path, out = sandbox
    assert git(path, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert git(path, "status", "--porcelain") == ""
    assert git(path, "remote") == ""
    for rel in ("backlog/config.yml", "src/greet.py", "tests/test_greet.py", "pytest.ini", ".claude-code-agile-hooks.json"):
        assert (path / rel).is_file(), rel
    config = json.loads((path / ".claude-code-agile-hooks.json").read_text())
    assert config["testCommand"] and config["testFirst"]["sourceGlobs"] and config["testFirst"]["testGlobs"]
    text = card_text(path)
    assert "id: TUT-1" in text and "status: To Do" in text
    assert 'git commit --allow-empty -S -m "Plan-Approved: TUT-1"' in out


def test_card_passes_the_plan_and_rule_checks(sandbox):
    """TASK-84#1 TASK-84#B2 the card passes require_implementation_plan's SOAP · AC · DoD check and has well-formed business rules."""
    path, _ = sandbox
    text = card_text(path)
    assert load_hook("require_implementation_plan").card_problems("TUT-1", text, "task") == []
    first = load_hook("require_test_first")
    view = subprocess.run(["backlog", "task", "view", "TUT-1", "--plain"], cwd=str(path),
                          capture_output=True, text=True, check=True).stdout  # the hook reads this, not the file
    card = first.parse_card(view)
    assert card["rules"] and first.rule_errors(card) == []


def test_test_command_passes_right_after_creation(sandbox):
    """TASK-84#1 the sandbox's testCommand passes before any change."""
    path, _ = sandbox
    command = json.loads((path / ".claude-code-agile-hooks.json").read_text())["testCommand"]
    res = subprocess.run(command, shell=True, cwd=str(path), capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


def test_non_empty_existing_path_is_left_alone(env, capsys):
    """TASK-84#1 TASK-84#B1 a non-empty existing path gets nothing and exit 2; an empty directory is fine."""
    busy = env / "busy"
    busy.mkdir()
    (busy / "keep.txt").write_text("mine")
    assert mts.main([str(busy)]) == 2
    assert os.listdir(busy) == ["keep.txt"]
    assert "비어 있지 않습니다" in capsys.readouterr().err
    empty = env / "empty"
    empty.mkdir()
    assert mts.main([str(empty)]) == 0


def test_tutorial_walks_the_workflow_in_order():
    """TASK-84#2 docs/tutorial.md has numbered sections sandbox → card → blocked 1 (sign) → start/branch → test first → implement → blocked 2 (Done) → blocked 3 (push), each holding its command, plus a safety paragraph."""
    text = tutorial()
    expected = [
        ("0. 준비", "setup_signing.py"),
        ("1. 샌드박스 만들기", "make_tutorial_sandbox.py"),
        ("2. ", "backlog task view TUT-1"),
        ("3. 막힘 1", 'git commit --allow-empty -S -m "Plan-Approved: TUT-1"'),
        ("4. 착수", "git switch -c task/TUT-1"),
        ("5. 테스트 먼저", "TUT-1#1"),
        ("6. 구현", "src/greet.py"),
        ("7. 막힘 2", "backlog task edit TUT-1 -s Done"),
        ("8. 막힘 3", "git push -u origin task/TUT-1"),
    ]
    sections = text.split("\n## ")[1:]
    numbered = [sec for sec in sections if sec[:1].isdigit() and sec[1:3] == ". "]
    assert len(numbered) == len(expected)
    for sec, (heading, command) in zip(numbered, expected):
        assert sec.startswith(heading) and command in sec, heading
    assert "safety" in text  # one paragraph for safety-only users


def test_tutorial_quotes_match_real_hook_output(sandbox, env):
    """TASK-84#2 TASK-84#B3 each blocked-scene quote in the tutorial appears in the real hook output for that scene."""
    path, _ = sandbox
    text = tutorial()
    hooks = installed_hooks(env)
    code, out = run_hook(hooks, "require_implementation_plan", path, 'backlog task edit TUT-1 -s "In Progress"')
    assert code == 2 and mts.QUOTES["plan"] in out and mts.QUOTES["plan"] in text
    # scenes 2 and 3 happen after the card is In Progress on its task branch, as in the tutorial
    subprocess.run(["backlog", "task", "edit", "TUT-1", "-s", "In Progress"], cwd=str(path), capture_output=True, check=True)
    git(path, "switch", "-q", "-c", "task/TUT-1")
    code, out = run_hook(hooks, "require_test_first", path, "backlog task edit TUT-1 -s Done")
    assert code == 2 and mts.QUOTES["test_first"] in out and mts.QUOTES["test_first"] in text
    code, out = run_hook(hooks, "pre_push_check", path, "git push -u origin task/TUT-1")
    assert code == 2 and mts.QUOTES["push"] in out and mts.QUOTES["push"] in text


def test_readme_links_the_tutorial():
    """TASK-84#3 README and docs/GUIDE.md install section link the tutorial."""
    with open(os.path.join(REPO, "README.md"), encoding="utf-8") as f:
        readme = f.read()
    with open(os.path.join(REPO, "docs", "GUIDE.md"), encoding="utf-8") as f:
        guide = f.read()
    section = guide[guide.index("## 설치 방법"):guide.index("### 워크플로 안내문은 훅과 함께 설치됩니다")]
    assert "(docs/tutorial.md)" in readme
    assert "(tutorial.md)" in section


def test_card_records_outputs():
    """TASK-84#D1 TASK-84#D2 the card notes hold coverage / lint output and, once Done, the user's walk-through."""
    tasks = os.path.join(REPO, "backlog", "tasks")
    name = next(n for n in os.listdir(tasks) if n.startswith("task-84 - "))
    with open(os.path.join(tasks, name), encoding="utf-8") as f:
        text = f.read()
    assert "passed" in text and "lint --strict" in text
    if "\nstatus: Done\n" in text:
        assert "- 증거: TASK-84#D2" in text


# == Coverage ==


def test_usage_errors(env, capsys):
    assert mts.main([]) == 2
    assert mts.main(["a", "b"]) == 2
    assert "usage" in capsys.readouterr().err


def test_tool_failure_is_reported(env, monkeypatch, capsys):
    monkeypatch.setattr(mts, "BACKLOG", "backlog-not-installed-for-test")
    assert mts.main([str(env / "fails")]) == 1
    assert "실패" in capsys.readouterr().err


def test_runs_as_a_script(env):
    res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "make_tutorial_sandbox.py")], capture_output=True, text=True)
    assert res.returncode == 2
