# ---
# title: test_doctor
# description: doctor.py 가 도구 · 설치 · 서명 · 프로젝트 설정을 읽기만 하며 OK · WARN · FAIL 과 고치는 명령을 내고, install.sh --doctor 와 README 설치 절이 맞는지 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-81
# created_date: '2026-12-10'
# updated_date: '2026-12-19'
# ---
# [왜] 처음 받은 사람이 설치가 됐는지 · 무엇이 빠졌는지 알 방법이 없었고, README 설치 경로도 틀렸다(TASK-81).
#   doctor 가 틀린 판정을 내거나 무언가를 고쳐 버리면 안 되므로 경우마다 고정한다.
# [동작] 준비: 가짜 HOME(설치 디렉터리 · settings.json · ~/.ssh) · 가짜 which/run · 임시 backlog 프로젝트 →
#   실행: doctor 의 check 함수 · main, install.sh --doctor(bash) → 단언: 항목별 수준 · 고치는 명령 · 종료 코드, 파일 불변
# [확인] 이 파일 자체. TASK-81 에서 처음 실패를 본 뒤 통과(카드 Notes).
# [한계] 실제 사용자 HOME · git 전역 설정은 쓰지 않는다(가짜 HOME · 주입한 설정 읽기). 실제 머신 출력은 사람이 본다(DoD 수동 검증).
# TASK-81: 처음 쓰는 사용자 A — README 설치 절 바로잡기 + doctor 점검 명령
import hashlib
import json
import os
import subprocess
import sys

import pytest

import doctor as dr

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPTS)
README = os.path.join(REPO, "README.md")
GUIDE = os.path.join(REPO, "docs", "GUIDE.md")
INSTALL_SH = os.path.join(REPO, "install.sh")
FP = "SHA256:" + "A" * 43


def levels(checks):
    return {c.name: c.level for c in checks}


def install_copy(home, *, skip=(), tamper=()):
    """Copy what install.sh copies into home's install dir and register every hook."""
    target = os.path.join(home, ".claude", "hooks", "claude-code-agile-hooks")
    os.makedirs(target, exist_ok=True)
    for rel in dr.installed_sources(REPO):
        name = os.path.basename(rel)
        if name in skip:
            continue
        with open(os.path.join(REPO, rel), "rb") as f:
            data = f.read()
        if name in tamper:
            data += b"\n# changed\n"
        with open(os.path.join(target, name), "wb") as f:
            f.write(data)
    with open(os.path.join(REPO, "settings.hooks.json"), encoding="utf-8") as f:
        settings = json.load(f)
    with open(os.path.join(home, ".claude", "settings.json"), "w", encoding="utf-8") as f:
        json.dump(settings, f)
    with open(os.path.join(target, "profile"), "w", encoding="utf-8") as f:
        f.write("personal\n")  # every hook is registered above (TASK-82)
    return target


def git_config(values):
    return lambda key: values.get(key)


# == AC/DoD ==


def test_readme_install_section_uses_the_clone_path_and_lists_prerequisites():
    """TASK-81#1 README and docs/GUIDE.md install sections run install.sh from the clone, list the prerequisites and point at --doctor."""
    with open(README, encoding="utf-8") as f:
        readme_text = f.read()
    with open(GUIDE, encoding="utf-8") as f:
        text = f.read()
    section = text[text.index("## 설치 방법"):text.index("### 워크플로 안내문은 훅과 함께 설치됩니다")]
    for target in (section, readme_text):
        assert "cd ~/githubs/claude-code-agile-hooks" not in target
        assert "./install.sh" in target
        for tool in ("python3", "3.9", "git", "backlog", "uv"):
            assert tool in target, tool
        assert "./install.sh --doctor" in target


def test_tools_are_reported_with_install_hints():
    """TASK-81#2 TASK-81#B2 missing python3 or git is FAIL, missing backlog or uv is WARN, each with a fix command."""
    found = {"python3": "/usr/bin/python3", "git": "/usr/bin/git", "backlog": "/x/backlog", "uv": "/x/uv"}
    ok = dr.check_tools(which=found.get, python_version=lambda: (3, 12))
    assert set(levels(ok).values()) == {"OK"}
    missing = dr.check_tools(which=lambda name: None, python_version=lambda: None)
    assert levels(missing) == {"python3": "FAIL", "git": "FAIL", "backlog": "WARN", "uv": "WARN"}
    assert all(c.fix for c in missing)
    old = dr.check_tools(which=found.get, python_version=lambda: (3, 8))
    assert levels(old)["python3"] == "FAIL"


def test_install_matches_the_repo_and_settings(tmp_path):
    """TASK-81#2 TASK-81#B3 an install identical to the repo with every hook registered is all OK."""
    install_copy(str(tmp_path))
    checks = dr.check_install(REPO, str(tmp_path))
    assert set(levels(checks).values()) == {"OK"}, [(c.name, c.level, c.message) for c in checks]


def test_install_problems_are_named(tmp_path):
    """TASK-81#2 TASK-81#B2 a changed file is WARN, a missing file, an unregistered hook or a registered path that does not exist is FAIL."""
    home = str(tmp_path)
    install_copy(home, skip=("workflow_guide.md",), tamper=("auto_stage.py",))
    path = os.path.join(home, ".claude", "settings.json")
    with open(path, encoding="utf-8") as f:
        settings = json.load(f)
    settings["hooks"]["Stop"] = []
    settings["hooks"].setdefault("SessionEnd", []).append(
        {"hooks": [{"type": "command", "command": "python3 $HOME/.claude/hooks/claude-code-agile-hooks/gone.py"}]})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(settings, f)
    found = levels(dr.check_install(REPO, home))
    assert found["files"] == "FAIL"
    assert found["registered"] == "FAIL"
    assert found["registered paths"] == "FAIL"
    checks = {c.name: c for c in dr.check_install(REPO, home)}
    assert "auto_stage.py" in checks["files"].message
    assert "workflow_guide.md" in checks["files"].message
    assert "./install.sh" in checks["files"].fix


def test_nothing_installed_is_fail(tmp_path):
    """TASK-81#2 no install directory or settings.json is FAIL with the install command."""
    checks = dr.check_install(REPO, str(tmp_path))
    assert levels(checks) == {"install dir": "FAIL", "settings.json": "FAIL"}
    assert all("./install.sh" in c.fix for c in checks)


def test_signing_setup_is_checked(tmp_path):
    """TASK-81#2 ssh signing, a signing key, an existing allowed_signers file and a well-formed human-signers list are OK; gaps are WARN with a fix."""
    home = str(tmp_path)
    target = os.path.join(home, ".claude", "hooks", "claude-code-agile-hooks")
    os.makedirs(target)
    allowed = os.path.join(home, ".ssh", "allowed_signers")
    os.makedirs(os.path.dirname(allowed))
    open(allowed, "w").close()
    with open(os.path.join(target, "human-signers"), "w") as f:
        f.write(f"# human\n{FP}\n")
    good = {"gpg.format": "ssh", "user.signingkey": "~/.ssh/k.pub", "gpg.ssh.allowedSignersFile": allowed}
    assert set(levels(dr.check_signing(home, git_config(good))).values()) == {"OK"}
    bad = dr.check_signing(home, git_config({"gpg.format": "openpgp"}))
    assert levels(bad) == {"gpg.format": "WARN", "user.signingkey": "WARN",
                           "allowedSignersFile": "WARN", "human-signers": "OK"}
    with open(os.path.join(target, "human-signers"), "w") as f:
        f.write("not-a-fingerprint\n")
    assert levels(dr.check_signing(home, git_config(good)))["human-signers"] == "WARN"
    os.remove(os.path.join(target, "human-signers"))
    missing = {c.name: c for c in dr.check_signing(home, git_config(good))}
    assert missing["human-signers"].level == "WARN"
    assert "human-signers" in missing["human-signers"].fix


def test_project_config_is_checked_only_in_a_backlog_project(tmp_path):
    """TASK-81#2 outside a backlog project nothing is checked; inside, the config must parse and its keys must have the right types."""
    assert dr.check_project(str(tmp_path)) == []
    proj = tmp_path / "proj"
    (proj / ".git").mkdir(parents=True)
    (proj / "backlog").mkdir()
    (proj / "backlog" / "config.yml").write_text("x: 1\n")
    assert levels(dr.check_project(str(proj))) == {"project config": "WARN"}
    (proj / ".claude-code-agile-hooks.json").write_text("{not json")
    assert levels(dr.check_project(str(proj))) == {"project config": "FAIL"}
    (proj / ".claude-code-agile-hooks.json").write_text(json.dumps({"testCommand": 1, "humanSigners": "human"}))
    bad = dr.check_project(str(proj / "backlog"))
    assert levels(bad) == {"project config": "FAIL"}
    assert "testCommand" in bad[0].message and "humanSigners" in bad[0].message
    (proj / ".claude-code-agile-hooks.json").write_text(json.dumps(
        {"testCommand": "pytest", "testFirst": {"sourceGlobs": ["a/**"], "testGlobs": ["t/**"]}, "humanSigners": ["human"]}))
    assert levels(dr.check_project(str(proj))) == {"project config": "OK"}


def test_doctor_only_reads(tmp_path, capsys):
    """TASK-81#2 TASK-81#B1 TASK-81#B2 main changes no file, prints a fix under each problem and exits 1 on FAIL, 0 on WARN only."""
    home = str(tmp_path)
    install_copy(home)
    before = {p: hashlib.sha256(open(os.path.join(r, p), "rb").read()).hexdigest()
              for r, _, fs in os.walk(home) for p in fs}
    code = dr.main([], home=home, cwd=home, which=lambda n: "/x/" + n,
                   python_version=lambda: (3, 12), git_config=git_config({}))
    out = capsys.readouterr().out
    assert code == 0
    assert "WARN" in out and "→" in out
    after = {p: hashlib.sha256(open(os.path.join(r, p), "rb").read()).hexdigest()
             for r, _, fs in os.walk(home) for p in fs}
    assert after == before
    assert dr.main([], home=home, cwd=home, which=lambda n: None, python_version=lambda: None,
                   git_config=git_config({})) == 1


def test_install_sh_runs_doctor(tmp_path):
    """TASK-81#3 install.sh --doctor runs doctor.py with its exit code and does not install; --help names --doctor."""
    env = {**os.environ, "HOME": str(tmp_path)}
    res = subprocess.run(["bash", INSTALL_SH, "--doctor"], env=env, capture_output=True, text=True, cwd=str(tmp_path))
    assert res.returncode == 1, res.stdout + res.stderr
    assert "install dir" in res.stdout
    assert not (tmp_path / ".claude").exists()
    helped = subprocess.run(["bash", INSTALL_SH, "--help"], env=env, capture_output=True, text=True)
    assert "--doctor" in helped.stdout


def test_card_records_outputs():
    """TASK-81#D1 TASK-81#D2 the card notes hold coverage / lint output and, once Done, this machine's --doctor output."""
    tasks = os.path.join(REPO, "backlog", "tasks")
    name = next(n for n in os.listdir(tasks) if n.startswith("task-81 - "))
    with open(os.path.join(tasks, name), encoding="utf-8") as f:
        text = f.read()
    assert "passed" in text and "lint --strict" in text
    if "\nstatus: Done\n" in text:
        assert "- 증거: TASK-81#D2" in text


# == Coverage ==


def test_main_entry_point_runs_as_a_script(tmp_path):
    res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "doctor.py")],
                         env={**os.environ, "HOME": str(tmp_path)}, capture_output=True, text=True, cwd=str(tmp_path))
    assert res.returncode == 1
    assert "install dir" in res.stdout


def test_defaults_read_the_real_environment():
    assert dr.default_python_version() is None or dr.default_python_version() >= (3, 0)
    assert dr.default_git_config("core.this-key-does-not-exist") is None


def test_default_python_version_handles_a_missing_or_broken_interpreter(monkeypatch, tmp_path):
    monkeypatch.setattr(dr.shutil, "which", lambda name: None)
    assert dr.default_python_version() is None
    broken = tmp_path / "python3"
    broken.write_text("#!/bin/sh\nexit 1\n")
    broken.chmod(0o755)
    monkeypatch.setattr(dr.shutil, "which", lambda name: str(broken))
    assert dr.default_python_version() is None


def test_unreadable_settings_json_is_fail(tmp_path):
    install_copy(str(tmp_path))
    with open(os.path.join(str(tmp_path), ".claude", "settings.json"), "w") as f:
        f.write("{")
    assert levels(dr.check_install(REPO, str(tmp_path)))["settings.json"] == "FAIL"


def test_hook_path_helper_ignores_other_commands():
    assert dr.hook_path("echo hi", "/h") is None
    assert dr.hook_path("python3 $HOME/.claude/hooks/x.py", "/h") == "/h/.claude/hooks/x.py"


def test_project_config_rejects_bad_test_first(tmp_path):
    proj = tmp_path / "p"
    (proj / ".git").mkdir(parents=True)
    (proj / "backlog").mkdir()
    (proj / "backlog" / "config.yml").write_text("x: 1\n")
    (proj / ".claude-code-agile-hooks.json").write_text(json.dumps({"testFirst": {"sourceGlobs": "a"}}))
    assert "testFirst" in dr.check_project(str(proj))[0].message
    (proj / ".claude-code-agile-hooks.json").write_text(json.dumps([1]))
    assert dr.check_project(str(proj))[0].level == "FAIL"


@pytest.mark.parametrize("value", ["SHA256:short", ""])
def test_human_signers_with_only_bad_or_no_lines_is_warn(tmp_path, value):
    target = tmp_path / ".claude" / "hooks" / "claude-code-agile-hooks"
    target.mkdir(parents=True)
    (target / "human-signers").write_text(value + "\n")
    checks = {c.name: c.level for c in dr.check_signing(str(tmp_path), git_config({}))}
    assert checks["human-signers"] == "WARN"


def test_files_changed_only_is_warn_and_missing_only_is_fail(tmp_path):
    changed = tmp_path / "a"
    install_copy(str(changed), tamper=("auto_stage.py",))
    files = {c.name: c for c in dr.check_install(REPO, str(changed))}["files"]
    assert files.level == "WARN" and "auto_stage.py" in files.message
    missing = tmp_path / "b"
    install_copy(str(missing), skip=("auto_stage.py",))
    files = {c.name: c for c in dr.check_install(REPO, str(missing))}["files"]
    assert files.level == "FAIL" and "저장소와 다름" not in files.message


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"hooks": []},
        {"hooks": {"PreToolUse": "not-a-list"}},
        {"hooks": {"PreToolUse": ["not-a-dict"]}},
        {"hooks": {"PreToolUse": [{"hooks": "not-a-list"}]}},
        {"hooks": {"PreToolUse": [{"hooks": ["not-a-dict"]}]}},
    ],
)
def test_check_install_rejects_malformed_settings_shapes(tmp_path, payload):
    install_copy(str(tmp_path))
    settings_path = tmp_path / ".claude" / "settings.json"
    settings_path.write_text(json.dumps(payload), encoding="utf-8")
    checks = {c.name: c for c in dr.check_install(REPO, str(tmp_path))}
    assert checks["settings.json"].level == "FAIL"


def test_check_signing_handles_unreadable_human_signers(tmp_path):
    target = tmp_path / ".claude" / "hooks" / "claude-code-agile-hooks"
    target.mkdir(parents=True)
    (target / "human-signers").write_bytes(b"\xff\xfe\x80")
    checks = {c.name: c for c in dr.check_signing(str(tmp_path), git_config({}))}
    assert checks["human-signers"].level == "FAIL"


def test_doctor_pipe_formats_flags_and_broken_pipe(tmp_path, capsys, monkeypatch):
    saved_sigpipe = dr.signal.getsignal(dr.signal.SIGPIPE) if hasattr(dr.signal, "SIGPIPE") else None
    try:
        _run_doctor_pipe_assertions(tmp_path, capsys, monkeypatch)
    finally:
        if saved_sigpipe is not None and hasattr(dr.signal, "SIGPIPE"):
            dr.signal.signal(dr.signal.SIGPIPE, saved_sigpipe)


def _run_doctor_pipe_assertions(tmp_path, capsys, monkeypatch):
    install_copy(str(tmp_path))
    assert dr.main(["--version"]) == 0
    assert "agile-hooks-install" in capsys.readouterr().out
    assert dr.main(["--unknown-flag"]) == 2
    capsys.readouterr()

    class _BadExitParser:
        def parse_args(self, _argv):
            raise SystemExit("bad")

    monkeypatch.setattr(dr, "_build_doctor_parser", lambda: _BadExitParser())
    monkeypatch.delattr(dr.signal, "SIGPIPE", raising=False)
    assert dr.main([]) == 2
    monkeypatch.undo()

    rc_json = dr.main(
        ["--json"],
        repo=REPO,
        home=str(tmp_path),
        cwd=str(tmp_path),
        which=lambda _n: "/usr/bin/x",
        python_version=lambda: (3, 12, 0),
        git_config=git_config({}),
    )
    assert rc_json == 0
    payload = json.loads(capsys.readouterr().out)
    assert (payload["schema_version"], payload["command"], payload["verdict"]) == (1, "doctor", "WARN")

    rc_ndjson = dr.main(
        ["--format", "ndjson"],
        repo=REPO,
        home=str(tmp_path),
        cwd=str(tmp_path),
        which=lambda _n: "/usr/bin/x",
        python_version=lambda: (3, 12, 0),
        git_config=git_config({}),
    )
    assert rc_ndjson == 0
    ndjson_lines = [json.loads(line) for line in capsys.readouterr().out.strip().splitlines()]
    assert ndjson_lines and all(r["command"] == "doctor" for r in ndjson_lines)

    monkeypatch.setattr(dr, "_emit_doctor_pipe", lambda _c, _f: (_ for _ in ()).throw(BrokenPipeError()))
    assert dr.main(["--json"], repo=REPO, home=str(tmp_path), cwd=str(tmp_path), which=lambda _n: "/usr/bin/x", python_version=lambda: (3, 12, 0), git_config=git_config({})) == 141
