# ---
# title: test_auto_stage
# description: auto_stage.py 훅의 동작과 경계 조건을 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] auto_stage.py 훅의 규칙이 바뀌어도 기존 동작 · 경계 조건이 깨지지 않았는지 기계로 지키려고. 훅을 만든 이유는 hooks/auto_stage.py 의 [왜] 에 있다.
# [동작] 준비: 훅에 넣을 JSON 페이로드(필요하면 임시 git 저장소 · 임시 디렉터리) → 실행: 훅 main 을 직접 부르거나 subprocess 로 실행 → 단언: 종료 코드 ·
#   stderr 사유 · 기록 파일
# [확인] 이 파일 자체 — 테스트 8개. 2026-12-04 전체 스위트 통과(TASK-79 Notes).
# [한계] Claude Code 가 실제로 보내는 페이로드 대신 테스트가 만든 JSON 을 넣는다 — 실제 이벤트 순서 · 필드 변화는 덮지 않는다(설치된 형태의 실행은
#   test_hook_runtime_contract.py 가 일부 본다).
import io
import json
import subprocess

import pytest

import auto_stage as astg


def run_main(monkeypatch, tool_name, tool_input):
    monkeypatch.setattr(
        "sys.stdin", io.StringIO(json.dumps({"tool_name": tool_name, "tool_input": tool_input}))
    )
    with pytest.raises(SystemExit) as exc_info:
        astg.main()
    return exc_info.value.code


def _init_repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-q", "--allow-empty", "-m", "init"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )


def _staged_files(repo):
    result = subprocess.run(["git", "-C", repo, "diff", "--cached", "--name-only"], capture_output=True, text=True)
    return result.stdout.splitlines()


def test_stages_edited_file(monkeypatch, tmp_path):
    _init_repo(tmp_path)
    f = tmp_path / "main.py"
    f.write_text("print(1)")
    code = run_main(monkeypatch, "Edit", {"file_path": str(f)})
    assert code == 0
    assert "main.py" in _staged_files(str(tmp_path))


def test_stages_written_file(monkeypatch, tmp_path):
    _init_repo(tmp_path)
    f = tmp_path / "new.py"
    f.write_text("x = 1")
    run_main(monkeypatch, "Write", {"file_path": str(f)})
    assert "new.py" in _staged_files(str(tmp_path))


def test_no_op_outside_git_repo(monkeypatch, tmp_path):
    f = tmp_path / "lone.py"
    f.write_text("x = 1")
    assert run_main(monkeypatch, "Edit", {"file_path": str(f)}) == 0


def test_no_op_for_other_tools(monkeypatch, tmp_path):
    _init_repo(tmp_path)
    f = tmp_path / "main.py"
    f.write_text("x")
    code = run_main(monkeypatch, "Read", {"file_path": str(f)})
    assert code == 0
    assert _staged_files(str(tmp_path)) == []


def test_no_op_when_file_does_not_exist(monkeypatch, tmp_path):
    _init_repo(tmp_path)
    assert run_main(monkeypatch, "Edit", {"file_path": str(tmp_path / "ghost.py")}) == 0


def test_main_exits_cleanly_on_malformed_stdin(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    with pytest.raises(SystemExit) as exc_info:
        astg.main()
    assert exc_info.value.code == 0


def test_git_toplevel_returns_none_outside_repo(tmp_path):
    assert astg.git_toplevel(str(tmp_path)) is None


def test_stage_file_returns_false_outside_repo(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("x")
    assert astg.stage_file(str(f)) is False
