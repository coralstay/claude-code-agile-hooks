# ---
# title: test_dead_rules_audit
# description: dead_rules_audit.py 훅의 동작과 경계 조건을 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] dead_rules_audit.py 훅의 규칙이 바뀌어도 기존 동작 · 경계 조건이 깨지지 않았는지 기계로 지키려고. 훅을 만든 이유는 hooks/dead_rules_audit.py 의
#   [왜] 에 있다.
# [동작] 준비: 훅에 넣을 JSON 페이로드(필요하면 임시 git 저장소 · 임시 디렉터리) → 실행: 훅 main 을 직접 부르거나 subprocess 로 실행 → 단언: 종료 코드 ·
#   stderr 사유 · 기록 파일
# [확인] 이 파일 자체 — 테스트 11개. 2026-12-04 전체 스위트 통과(TASK-79 Notes).
# [한계] Claude Code 가 실제로 보내는 페이로드 대신 테스트가 만든 JSON 을 넣는다 — 실제 이벤트 순서 · 필드 변화는 덮지 않는다(설치된 형태의 실행은
#   test_hook_runtime_contract.py 가 일부 본다).
import io
import json
import os

import pytest

import dead_rules_audit as dra


@pytest.fixture(autouse=True)
def isolate_log(tmp_path, monkeypatch):
    path = str(tmp_path / "dead-rules-audit.jsonl")
    monkeypatch.setattr(dra, "LOG_PATH", path)
    yield path


def run_main(monkeypatch, event):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(event)))
    with pytest.raises(SystemExit) as exc_info:
        dra.main()
    return exc_info.value.code


def read_records(path):
    return [json.loads(line) for line in open(path).read().splitlines()]


def test_session_start_counts_rules_in_claude_md(monkeypatch, isolate_log, tmp_path):
    (tmp_path / "CLAUDE.md").write_text(
        "# Rules\n- Always write tests\n- Never commit secrets\nSome prose line.\n"
    )
    code = run_main(monkeypatch, {"hook_event_name": "SessionStart", "session_id": "s1", "cwd": str(tmp_path)})
    assert code == 0
    record = read_records(isolate_log)[0]
    assert record["rule_count"] == 2


def test_session_start_no_claude_md(monkeypatch, isolate_log, tmp_path):
    run_main(monkeypatch, {"hook_event_name": "SessionStart", "session_id": "s2", "cwd": str(tmp_path)})
    record = read_records(isolate_log)[0]
    assert record["rule_count"] == 0


def test_post_tool_use_logs_edit(monkeypatch, isolate_log):
    run_main(
        monkeypatch,
        {"hook_event_name": "PostToolUse", "session_id": "s3", "tool_input": {"file_path": "/x/main.py"}},
    )
    record = read_records(isolate_log)[0]
    assert record["event"] == "edit"
    assert record["file_path"] == "/x/main.py"


def test_session_end_produces_scorecard(monkeypatch, isolate_log, tmp_path):
    (tmp_path / "CLAUDE.md").write_text("- Always write tests\n")
    run_main(monkeypatch, {"hook_event_name": "SessionStart", "session_id": "s4", "cwd": str(tmp_path)})
    run_main(monkeypatch, {"hook_event_name": "PostToolUse", "session_id": "s4", "tool_input": {"file_path": "/x/a.py"}})
    run_main(monkeypatch, {"hook_event_name": "PostToolUse", "session_id": "s4", "tool_input": {"file_path": "/x/b.py"}})
    run_main(monkeypatch, {"hook_event_name": "SessionEnd", "session_id": "s4"})

    records = read_records(isolate_log)
    scorecard = [r for r in records if r["event"] == "scorecard"][0]
    assert scorecard["rule_count"] == 1
    assert scorecard["edit_count"] == 2


def test_session_end_ignores_other_sessions(monkeypatch, isolate_log, tmp_path):
    run_main(monkeypatch, {"hook_event_name": "PostToolUse", "session_id": "other", "tool_input": {"file_path": "/x"}})
    run_main(monkeypatch, {"hook_event_name": "SessionEnd", "session_id": "s5"})
    scorecard = [r for r in read_records(isolate_log) if r["event"] == "scorecard"][0]
    assert scorecard["edit_count"] == 0


def test_main_exits_cleanly_on_malformed_stdin(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    with pytest.raises(SystemExit) as exc_info:
        dra.main()
    assert exc_info.value.code == 0


def test_extract_rules_variants():
    content = "Do this thing\nDon't do that\nrandom prose\n- Always test\n* Use ruff\nNever skip\n"
    rules = dra.extract_rules(content)
    assert len(rules) == 5
    assert "random prose" not in rules


def test_find_claude_md_present_and_absent(tmp_path):
    assert dra.find_claude_md(str(tmp_path)) is None
    (tmp_path / "CLAUDE.md").write_text("x")
    assert dra.find_claude_md(str(tmp_path)) == str(tmp_path / "CLAUDE.md")


def test_session_end_without_log_writes_zero_scorecard(monkeypatch, isolate_log):
    run_main(monkeypatch, {"hook_event_name": "SessionEnd", "session_id": "s7"})
    [record] = read_records(isolate_log)
    assert record["event"] == "scorecard"
    assert record["rule_count"] == 0
    assert record["edit_count"] == 0


def test_session_end_skips_malformed_lines_and_old_scorecards(monkeypatch, isolate_log):
    with open(isolate_log, "w") as f:
        f.write("not json\n")
        f.write(json.dumps({"event": "session_start", "session_id": "s8", "rule_count": 4}) + "\n")
        f.write(json.dumps({"event": "scorecard", "session_id": "s8", "rule_count": 99, "edit_count": 99}) + "\n")
        f.write(json.dumps({"event": "edit", "session_id": "s8"}) + "\n")
    run_main(monkeypatch, {"hook_event_name": "SessionEnd", "session_id": "s8"})
    record = json.loads(open(isolate_log).read().splitlines()[-1])
    assert (record["rule_count"], record["edit_count"]) == (4, 1)


def test_unknown_event_writes_nothing(monkeypatch, isolate_log):
    assert run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s9"}) == 0
    assert not os.path.exists(isolate_log)
