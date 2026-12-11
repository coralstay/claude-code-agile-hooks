# ---
# title: test_setup_signing
# description: setup_signing.py 가 키 목록 · 미리보기 · --apply 로 human-signers · allowed_signers · git 전역 서명 설정을 덮지 않고 채우는지 임시 키와 가짜 HOME 으로 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-83
# created_date: '2026-12-11'
# updated_date: '2026-12-11'
# ---
# [왜] 사람 서명 게이트는 human-signers · allowed_signers · git ssh 서명 설정이 모두 맞아야 돌고, 하나라도 빠지면 모든 프로젝트의
#   In Progress 가 막힌다. 설정 도우미가 기존 값을 덮거나 AI 키를 사람 키로 올리면 게이트가 무너지므로 경우마다 고정한다(TASK-83).
# [동작] 준비: ssh-keygen -N '' 로 만든 임시 사람 · AI 키, 가짜 HOME, GIT_CONFIG_GLOBAL 로 가리킨 임시 git 설정 → 실행: setup_signing
#   함수 · main → 단언: 목록 · 미리보기 출력, --apply 뒤 파일 줄 · git 값, 다른 값 보존, 같은 키 거부, README · doctor 연결
# [확인] 이 파일 자체. TASK-83 에서 처음 실패를 본 뒤 통과(카드 Notes).
# [한계] 실제 사용자 키 · ~/.ssh · 전역 git 설정은 쓰지 않는다. ssh-agent 키 목록은 ssh-add 호출을 흉내 낸다.
# TASK-83: 처음 쓰는 사용자 C — 서명 설정 도우미(setup_signing.py)
import os
import subprocess

import pytest

import doctor as dr
import setup_signing as ss

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SCRIPTS)


def make_key(directory, name):
    path = os.path.join(directory, name)
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", path], check=True)
    return path + ".pub"


@pytest.fixture
def env(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".ssh").mkdir(parents=True)
    gitconfig = tmp_path / "gitconfig"
    gitconfig.write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(gitconfig))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for var in ("GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS"):
        monkeypatch.delenv(var, raising=False)
    human = make_key(str(home / ".ssh"), "human")
    ai = make_key(str(home / ".ssh"), "ai")
    return {"home": str(home), "human": human, "ai": ai}


def no_agent(argv, **kwargs):
    return subprocess.CompletedProcess(argv, 1, "", "no agent")


def run_main(env, *args):
    return ss.main(list(args), home=env["home"], agent=no_agent)


def signers_path(home):
    return os.path.join(home, ".claude", "hooks", "claude-code-agile-hooks", "human-signers")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# == AC/DoD ==


def test_without_keys_it_lists_keys_and_writes_nothing(env, capsys):
    """TASK-83#1 TASK-83#B3 no --human: list ~/.ssh/*.pub and agent keys with fingerprints, write nothing."""
    agent_line = read(env["ai"])

    def agent(argv, **kwargs):
        return subprocess.CompletedProcess(argv, 0, agent_line, "")

    assert ss.main([], home=env["home"], agent=agent) == 0
    out = capsys.readouterr().out
    assert ss.fingerprint(env["human"]) in out
    assert "ssh-agent" in out and ss.fingerprint(env["ai"]) in out
    assert not os.path.exists(signers_path(env["home"]))
    assert ss.git_get("gpg.format") is None


def test_preview_shows_what_would_be_written(env, capsys):
    """TASK-83#1 TASK-83#B3 --human/--ai without --apply prints every planned write and changes nothing."""
    assert run_main(env, "--human", env["human"], "--ai", env["ai"]) == 0
    out = capsys.readouterr().out
    for phrase in ("human-signers", ss.fingerprint(env["human"]), "allowed_signers", "human ", "ai-claude-code ",
                   "gpg.format", "user.signingkey", "gpg.ssh.allowedSignersFile", "--apply"):
        assert phrase in out, phrase
    assert not os.path.exists(signers_path(env["home"]))
    assert not os.path.exists(os.path.join(env["home"], ".ssh", "allowed_signers"))
    assert ss.git_get("gpg.format") is None


def test_apply_writes_and_is_idempotent(env, capsys):
    """TASK-83#2 TASK-83#B1 --apply writes the fingerprint, both allowed_signers lines and the git settings; a second run finds everything the same."""
    assert run_main(env, "--human", env["human"], "--ai", env["ai"], "--apply") == 0
    assert read(signers_path(env["home"])).strip().splitlines()[-1] == ss.fingerprint(env["human"])
    allowed = read(os.path.join(env["home"], ".ssh", "allowed_signers"))
    assert ("human " + read(env["human"]).split(" ")[0]) in allowed
    assert ("ai-claude-code " + read(env["ai"]).split(" ")[0]) in allowed
    assert ss.git_get("gpg.format") == "ssh"
    assert ss.git_get("user.signingkey") == env["human"]
    assert ss.git_get("gpg.ssh.allowedSignersFile") == os.path.join(env["home"], ".ssh", "allowed_signers")
    capsys.readouterr()
    assert run_main(env, "--human", env["human"], "--ai", env["ai"], "--apply") == 0
    out = capsys.readouterr().out
    assert "이미 같음" in out and "추가" not in out.replace("추가할 것 없음", "")
    assert read(signers_path(env["home"])).count(ss.fingerprint(env["human"])) == 1
    assert "GIT_CONFIG_VALUE_0" in out  # AI key settings.json env lines are only printed


def test_existing_different_values_are_kept(env, capsys):
    """TASK-83#2 TASK-83#B1 a different existing git value is shown as differing and left alone; other file lines stay."""
    subprocess.run(["git", "config", "--global", "gpg.format", "openpgp"], check=True)
    allowed = os.path.join(env["home"], ".ssh", "allowed_signers")
    with open(allowed, "w") as f:
        f.write("someone ssh-ed25519 AAAAexisting\n")
    assert run_main(env, "--human", env["human"], "--apply") == 0
    out = capsys.readouterr().out
    assert "다름" in out and "openpgp" in out
    assert ss.git_get("gpg.format") == "openpgp"
    assert read(allowed).startswith("someone ssh-ed25519 AAAAexisting\n")


def test_allowed_signers_with_options_counts_as_present(env, capsys):
    """TASK-83#2 TASK-83#B1 a line with options (valid-before, namespaces) for the same principal and key is already present; the same key under another principal is shown as differing; nothing is appended."""
    allowed = os.path.join(env["home"], ".ssh", "allowed_signers")
    human_key = read(env["human"]).split()[:2]
    ai_key = read(env["ai"]).split()[:2]
    original = (f'human valid-before="20991231",namespaces="git" {human_key[0]} {human_key[1]} comment\n'
                f'someone-else {ai_key[0]} {ai_key[1]}\n')
    with open(allowed, "w") as f:
        f.write(original)
    assert run_main(env, "--human", env["human"], "--ai", env["ai"], "--apply") == 0
    out = capsys.readouterr().out
    assert f"[이미 같음] {allowed}" in out and f"[다름] {allowed}" in out and "someone-else" in out
    assert read(allowed) == original


def test_same_key_for_human_and_ai_is_refused(env, capsys):
    """TASK-83#2 TASK-83#B2 --human and --ai pointing at the same key writes nothing and exits 2."""
    assert run_main(env, "--human", env["human"], "--ai", env["human"], "--apply") == 2
    assert "같은 키" in capsys.readouterr().err
    assert not os.path.exists(signers_path(env["home"]))


def test_readme_and_doctor_point_at_the_helper(tmp_path):
    """TASK-83#3 README's plan-approval section has a first-setup paragraph using setup_signing.py, and doctor's signing fixes name it."""
    with open(os.path.join(REPO, "README.md"), encoding="utf-8") as f:
        text = f.read()
    assert "scripts/setup_signing.py --human" in text and "처음 설정" in text
    checks = dr.check_signing(str(tmp_path), lambda key: None)
    assert all("setup_signing.py" in c.fix for c in checks if c.level != "OK")


def test_card_records_outputs():
    """TASK-83#D1 TASK-83#D2 the card notes hold coverage / lint output and, once Done, this machine's preview run."""
    tasks = os.path.join(REPO, "backlog", "tasks")
    name = next(n for n in os.listdir(tasks) if n.startswith("task-83 - "))
    text = read(os.path.join(tasks, name))
    assert "passed" in text and "lint --strict" in text
    if "\nstatus: Done\n" in text:
        assert "- 증거: TASK-83#D2" in text


# == Coverage ==


def test_bad_arguments_and_missing_key(env, capsys):
    assert run_main(env, "--human") == 2
    assert run_main(env, "--bogus") == 2
    assert run_main(env, "--human", os.path.join(env["home"], "nope.pub")) == 2
    assert "없습니다" in capsys.readouterr().err


def test_fingerprint_of_unreadable_key_is_none(tmp_path):
    bad = tmp_path / "bad.pub"
    bad.write_text("not a key\n")
    assert ss.fingerprint(str(bad)) is None


def test_main_entry_point_runs_as_a_script(env):
    res = subprocess.run(["python3", os.path.join(SCRIPTS, "setup_signing.py")],
                         env={**os.environ, "HOME": env["home"]}, capture_output=True, text=True)
    assert res.returncode == 0
    assert "human.pub" in res.stdout


def test_list_skips_unreadable_pub_files(env, capsys):
    with open(os.path.join(env["home"], ".ssh", "broken.pub"), "w") as f:
        f.write("garbage\n")
    assert run_main(env) == 0
    assert "broken.pub" not in capsys.readouterr().out


def test_allowed_signers_ignores_lines_without_a_key(env, capsys):
    allowed = os.path.join(env["home"], ".ssh", "allowed_signers")
    with open(allowed, "w") as f:
        f.write("\n# comment line\nbroken\n")
    assert run_main(env, "--human", env["human"]) == 0
    assert f"[추가] {allowed}" in capsys.readouterr().out
