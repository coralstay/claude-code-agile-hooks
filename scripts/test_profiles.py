# ---
# title: test_profiles
# description: 설치 프로필(safety · backlog · personal) 표가 모든 훅을 한 번씩 매기고, merge_settings · install.sh · doctor 가 프로필대로 등록 · 정리 · 점검하는지 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-82
# created_date: '2026-12-10'
# updated_date: '2026-12-19'
# ---
# [왜] install.sh 가 훅 39개를 무조건 전부 걸어, 개인용 관측 · 기록 훅까지 남의 세션에 걸리고 SessionStart 컨텍스트가 커졌다(TASK-82).
#   프로필을 바꿀 때 다른 도구의 훅을 지우면 안 되므로 경우마다 고정한다.
# [동작] 준비: profiles.tsv · settings.hooks.json, 가짜 HOME 과 다른 도구 훅이 섞인 settings.json → 실행: merge_settings 함수 ·
#   CLI, install.sh --profile(bash), doctor.check_install → 단언: 프로필별 등록 집합, 프로필 밖 정리, 다른 도구 보존, 프로필 기록 · 점검
# [확인] 이 파일 자체. TASK-82 에서 처음 실패를 본 뒤 통과(카드 Notes).
# [한계] 실제 사용자 settings.json 은 쓰지 않는다(가짜 HOME). 프로필 배정이 옳은지는 사람이 정한 표를 따른다.
# TASK-82: 처음 쓰는 사용자 B — 설치 프로필(safety · backlog · personal) + 개인 훅 분리
import json
import os
import subprocess

import pytest

import doctor as dr
import merge_settings as ms

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPTS)
INSTALL_SH = os.path.join(REPO, "install.sh")
OTHER = {"type": "command", "command": "other-tool --hook"}


def repo_hooks():
    with open(os.path.join(REPO, "settings.hooks.json"), encoding="utf-8") as f:
        return json.load(f)["hooks"]


def hook_names(hooks):
    return {os.path.basename(h["command"]).removesuffix(".py")
            for groups in hooks.values() for g in groups for h in g.get("hooks", [])
            if ms.CURRENT_DIR in h.get("command", "")}


def hook_modules():
    return {n[:-3] for n in os.listdir(os.path.join(REPO, "hooks"))
            if n.endswith(".py") and not n.startswith("test_") and n != "conftest.py"}


# == AC/DoD ==


def test_every_hook_has_exactly_one_profile():
    """TASK-82#1 TASK-82#B1 profiles.tsv names each hook module once with one of the three profiles."""
    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    assert set(table) == hook_modules()
    assert set(table.values()) == set(ms.PROFILES)
    with open(os.path.join(REPO, "profiles.tsv"), encoding="utf-8") as f:
        names = [l.split("\t")[0] for l in f if l.strip() and not l.startswith("#")]
    assert len(names) == len(set(names))


def test_every_registered_command_is_in_the_table():
    """TASK-82#1 every hook settings.hooks.json registers has a profile."""
    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    assert hook_names(repo_hooks()) <= set(table)


def test_profiles_are_cumulative_and_filter_registration():
    """TASK-82#2 TASK-82#B3 safety < backlog < personal; filtering keeps only the chosen profile's hooks."""
    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    sizes = []
    for profile in ms.PROFILES:
        kept = hook_names(ms.filter_hooks(repo_hooks(), table, profile))
        assert kept == {h for h, p in table.items() if ms.PROFILES.index(p) <= ms.PROFILES.index(profile)} & hook_names(repo_hooks())
        sizes.append(len(kept))
    assert sizes == sorted(sizes) and sizes[0] < sizes[-1]
    assert ms.DEFAULT_PROFILE == "backlog"


def test_switching_down_prunes_only_our_entries(tmp_path):
    """TASK-82#2 TASK-82#B2 going personal -> safety removes this repo's out-of-profile entries and keeps other tools' hooks."""
    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    settings = {"hooks": {"Stop": [{"hooks": [OTHER]}]}, "theme": "dark"}
    full, _ = ms.merge_hooks(settings, ms.filter_hooks(repo_hooks(), table, "personal"), home=str(tmp_path))
    safety_hooks = ms.filter_hooks(repo_hooks(), table, "safety")
    merged, _ = ms.merge_hooks(full, safety_hooks, home=str(tmp_path))
    pruned, removed = ms.prune_hooks(merged, safety_hooks, home=str(tmp_path))
    assert hook_names(pruned["hooks"]) == hook_names(safety_hooks)
    assert removed and all(kind == "removed" for *_, kind in removed)
    assert OTHER in pruned["hooks"]["Stop"][0]["hooks"]
    assert pruned["theme"] == "dark"
    assert all(g.get("hooks") for groups in pruned["hooks"].values() for g in groups)


def test_install_sh_profile_registers_and_records(tmp_path):
    """TASK-82#2 TASK-82#B2 TASK-82#B3 install.sh defaults to backlog, --profile safety narrows it and writes the profile file, an unknown profile is a usage error."""
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [OTHER]}]}}))
    env = {**os.environ, "HOME": str(home)}
    target = home / ".claude" / "hooks" / "claude-code-agile-hooks"

    def installed():
        return hook_names(json.loads((home / ".claude" / "settings.json").read_text())["hooks"])

    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    assert subprocess.run(["bash", INSTALL_SH], env=env, capture_output=True, text=True).returncode == 0
    assert (target / "profile").read_text().strip() == "backlog"
    assert installed() == hook_names(ms.filter_hooks(repo_hooks(), table, "backlog"))
    res = subprocess.run(["bash", INSTALL_SH, "--profile", "safety"], env=env, capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr
    assert (target / "profile").read_text().strip() == "safety"
    assert installed() == hook_names(ms.filter_hooks(repo_hooks(), table, "safety"))
    assert OTHER in json.loads((home / ".claude" / "settings.json").read_text())["hooks"]["Stop"][0]["hooks"]
    bad = subprocess.run(["bash", INSTALL_SH, "--profile", "everything"], env=env, capture_output=True, text=True)
    assert bad.returncode == 2
    assert (target / "profile").read_text().strip() == "safety"


def test_doctor_checks_against_the_installed_profile(tmp_path):
    """TASK-82#3 doctor reports hooks missing for the installed profile (FAIL) and hooks registered outside it (WARN)."""
    home = tmp_path
    target = home / ".claude" / "hooks" / "claude-code-agile-hooks"
    target.mkdir(parents=True)
    for rel in dr.installed_sources(REPO):
        (target / os.path.basename(rel)).write_bytes(open(os.path.join(REPO, rel), "rb").read())
    table = ms.load_profiles(os.path.join(REPO, "profiles.tsv"))
    (target / "profile").write_text("safety\n")
    (home / ".claude" / "settings.json").write_text(json.dumps({"hooks": ms.filter_hooks(repo_hooks(), table, "safety")}))
    assert {c.name: c.level for c in dr.check_install(REPO, str(home))}["registered"] == "OK"
    (home / ".claude" / "settings.json").write_text(json.dumps({"hooks": ms.filter_hooks(repo_hooks(), table, "personal")}))
    reg = {c.name: c for c in dr.check_install(REPO, str(home))}["registered"]
    assert reg.level == "WARN" and "밖인데 등록된 훅" in reg.message
    (target / "profile").write_text("personal\n")
    (home / ".claude" / "settings.json").write_text(json.dumps({"hooks": ms.filter_hooks(repo_hooks(), table, "safety")}))
    reg = {c.name: c for c in dr.check_install(REPO, str(home))}["registered"]
    assert reg.level == "FAIL" and "--profile personal" in reg.fix


def test_readme_documents_profiles():
    """TASK-82#3 README and docs/GUIDE.md install section have the profile table and --profile usage."""
    with open(os.path.join(REPO, "README.md"), encoding="utf-8") as f:
        readme_text = f.read()
    with open(os.path.join(REPO, "docs", "GUIDE.md"), encoding="utf-8") as f:
        text = f.read()
    section = text[text.index("## 설치 방법"):text.index("### 워크플로 안내문은 훅과 함께 설치됩니다")]
    for target in (section, readme_text):
        for phrase in ("--profile", "safety", "backlog", "personal", "profiles.tsv"):
            assert phrase in target, phrase


def test_card_records_outputs():
    """TASK-82#D1 TASK-82#D2 the card notes hold coverage / lint output and, once Done, this machine's reinstall + doctor output."""
    tasks = os.path.join(REPO, "backlog", "tasks")
    name = next(n for n in os.listdir(tasks) if n.startswith("task-82 - "))
    with open(os.path.join(tasks, name), encoding="utf-8") as f:
        text = f.read()
    assert "passed" in text and "lint --strict" in text
    if "\nstatus: Done\n" in text:
        assert "- 증거: TASK-82#D2" in text


# == Coverage ==


def test_load_profiles_rejects_unknown_profile(tmp_path):
    bad = tmp_path / "p.tsv"
    bad.write_text("# c\nfoo\twhatever\n")
    with pytest.raises(ValueError):
        ms.load_profiles(str(bad))


def test_merge_settings_cli_profile_errors(tmp_path):
    hooks = os.path.join(REPO, "settings.hooks.json")
    settings = str(tmp_path / "s.json")
    assert ms.main(["x", settings, hooks, "--profile"]) == 2
    assert ms.main(["x", settings, hooks, "--profile", "nope"]) == 2
    assert ms.main(["x", settings, hooks, "--profile", "safety"]) == 0
    assert ms.main(["x", settings, hooks, "--profile", "safety"]) == 0


def test_prune_leaves_settings_without_hooks_alone(tmp_path):
    pruned, removed = ms.prune_hooks({"theme": "x"}, {}, home=str(tmp_path))
    assert pruned == {"theme": "x"} and removed == []


def test_doctor_without_profile_file_assumes_personal(tmp_path):
    target = tmp_path / ".claude" / "hooks" / "claude-code-agile-hooks"
    target.mkdir(parents=True)
    assert dr.installed_profile(str(tmp_path)) == ("personal", False)
    (target / "profile").write_text("garbage\n")
    assert dr.installed_profile(str(tmp_path)) == ("personal", False)
    (target / "profile").write_text("safety\n")
    assert dr.installed_profile(str(tmp_path)) == ("safety", True)


def test_check_install_warns_when_profile_is_not_recorded(tmp_path):
    target = tmp_path / ".claude" / "hooks" / "claude-code-agile-hooks"
    target.mkdir(parents=True)
    for rel in dr.installed_sources(REPO):
        (target / os.path.basename(rel)).write_bytes(open(os.path.join(REPO, rel), "rb").read())
    (tmp_path / ".claude" / "settings.json").write_text(json.dumps({"hooks": repo_hooks()}))
    checks = {c.name: c for c in dr.check_install(REPO, str(tmp_path))}
    assert checks["profile"].level == "WARN" and "--profile" in checks["profile"].fix
    assert checks["registered"].level == "OK"
