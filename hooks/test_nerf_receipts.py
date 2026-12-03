# ---
# title: test_nerf_receipts
# description: nerf_receipts.py 훅의 동작과 경계 조건을 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] nerf_receipts.py 훅의 규칙이 바뀌어도 기존 동작 · 경계 조건이 깨지지 않았는지 기계로 지키려고. 훅을 만든 이유는 hooks/nerf_receipts.py 의 [왜] 에
#   있다.
# [동작] 준비: 훅에 넣을 JSON 페이로드(필요하면 임시 git 저장소 · 임시 디렉터리) → 실행: 훅 main 을 직접 부르거나 subprocess 로 실행 → 단언: 종료 코드 ·
#   stderr 사유 · 기록 파일
# [확인] 이 파일 자체 — 테스트 15개. 2026-12-04 전체 스위트 통과(TASK-79 Notes).
# [한계] Claude Code 가 실제로 보내는 페이로드 대신 테스트가 만든 JSON 을 넣는다 — 실제 이벤트 순서 · 필드 변화는 덮지 않는다(설치된 형태의 실행은
#   test_hook_runtime_contract.py 가 일부 본다).
import io
import json
import os

import pytest

import nerf_receipts as nr


@pytest.fixture(autouse=True)
def isolate_log(tmp_path, monkeypatch):
    path = str(tmp_path / "nerf-receipts.jsonl")
    monkeypatch.setattr(nr, "LOG_PATH", path)
    yield path


def make_transcript(tmp_path, entries):
    path = tmp_path / "transcript.jsonl"
    with open(path, "w") as f:
        for entry in entries:
            f.write(json.dumps(entry) + "\n")
    return str(path)


ASSISTANT_ENTRY = {
    "type": "assistant",
    "message": {
        "model": "claude-sonnet-5",
        "usage": {
            "iterations": [
                {"input_tokens": 10, "output_tokens": 20, "cache_read_input_tokens": 5, "cache_creation_input_tokens": 1}
            ]
        },
    },
}


def run_main(monkeypatch, event):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(event)))
    with pytest.raises(SystemExit) as exc_info:
        nr.main()
    return exc_info.value.code


def read_records(path):
    return [json.loads(line) for line in open(path).read().splitlines()]


def test_posttooluse_records_model_and_tokens(monkeypatch, isolate_log, tmp_path):
    transcript = make_transcript(tmp_path, [ASSISTANT_ENTRY])
    code = run_main(
        monkeypatch,
        {
            "hook_event_name": "PostToolUse",
            "session_id": "s1",
            "transcript_path": transcript,
            "tool_name": "Edit",
            "tool_input": {"file_path": "/x/main.py"},
        },
    )
    assert code == 0
    record = read_records(isolate_log)[0]
    assert record["model"] == "claude-sonnet-5"
    assert record["tokens"]["input_tokens"] == 10
    assert record["tokens"]["output_tokens"] == 20
    assert record["file_path"] == "/x/main.py"


def test_posttoolusefailure_marks_failed(monkeypatch, isolate_log, tmp_path):
    transcript = make_transcript(tmp_path, [ASSISTANT_ENTRY])
    run_main(
        monkeypatch,
        {"hook_event_name": "PostToolUseFailure", "session_id": "s2", "transcript_path": transcript, "tool_name": "Bash"},
    )
    record = read_records(isolate_log)[0]
    assert record["failed"] is True
    assert record["tool_name"] == "Bash"


def test_stop_event_records_without_tool_fields(monkeypatch, isolate_log, tmp_path):
    transcript = make_transcript(tmp_path, [ASSISTANT_ENTRY])
    run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s3", "transcript_path": transcript})
    record = read_records(isolate_log)[0]
    assert record["event"] == "Stop"
    assert "tool_name" not in record


def test_sums_multiple_iterations(monkeypatch, isolate_log, tmp_path):
    entry = json.loads(json.dumps(ASSISTANT_ENTRY))
    entry["message"]["usage"]["iterations"].append(
        {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
    )
    transcript = make_transcript(tmp_path, [entry])
    run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s4", "transcript_path": transcript})
    record = read_records(isolate_log)[0]
    assert record["tokens"]["input_tokens"] == 11
    assert record["tokens"]["output_tokens"] == 22


def test_picks_most_recent_assistant_message(monkeypatch, isolate_log, tmp_path):
    older = json.loads(json.dumps(ASSISTANT_ENTRY))
    older["message"]["model"] = "claude-opus-5"
    transcript = make_transcript(tmp_path, [older, ASSISTANT_ENTRY])
    run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s5", "transcript_path": transcript})
    record = read_records(isolate_log)[0]
    assert record["model"] == "claude-sonnet-5"


def test_handles_missing_transcript_gracefully(monkeypatch, isolate_log):
    code = run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s6", "transcript_path": "/no/such/file.jsonl"})
    assert code == 0
    record = read_records(isolate_log)[0]
    assert record["model"] is None
    assert record["tokens"] is None


def test_handles_missing_transcript_path_field(monkeypatch, isolate_log):
    run_main(monkeypatch, {"hook_event_name": "Stop", "session_id": "s7"})
    record = read_records(isolate_log)[0]
    assert record["model"] is None


def test_main_exits_cleanly_on_malformed_stdin(monkeypatch, isolate_log):
    import os

    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    with pytest.raises(SystemExit) as exc_info:
        nr.main()
    assert exc_info.value.code == 0
    assert not os.path.exists(isolate_log)


def test_latest_assistant_usage_skips_non_assistant_entries(tmp_path):
    transcript = make_transcript(tmp_path, [{"type": "user", "message": {}}, ASSISTANT_ENTRY])
    model, usage = nr.latest_assistant_usage(transcript)
    assert model == "claude-sonnet-5"
    assert usage is not None


def test_latest_assistant_usage_handles_malformed_line(tmp_path):
    path = tmp_path / "t.jsonl"
    with open(path, "w") as f:
        f.write("not json\n")
        f.write(json.dumps(ASSISTANT_ENTRY) + "\n")
    model, _ = nr.latest_assistant_usage(str(path))
    assert model == "claude-sonnet-5"


def test_sum_tokens_empty_usage():
    totals = nr.sum_tokens({})
    assert totals["input_tokens"] == 0


def test_latest_assistant_usage_walks_back_past_unusable_lines(tmp_path):
    path = tmp_path / "t.jsonl"
    with open(path, "w") as f:
        f.write(json.dumps(ASSISTANT_ENTRY) + "\n")  # oldest: the only usable one
        f.write(json.dumps({"type": "user", "message": {}}) + "\n")
        f.write("not json\n")
        f.write("\n")
        f.write(json.dumps({"type": "assistant", "message": {"model": "m-without-usage"}}) + "\n")
    assert nr.latest_assistant_usage(str(path)) == ("claude-sonnet-5", ASSISTANT_ENTRY["message"]["usage"])


def test_latest_assistant_usage_none_when_no_usable_entry(tmp_path):
    transcript = make_transcript(tmp_path, [{"type": "user", "message": {}}, {"type": "assistant", "message": {}}])
    assert nr.latest_assistant_usage(transcript) == (None, None)


def test_latest_assistant_usage_unreadable_transcript(tmp_path, monkeypatch):
    # TASK-43: chmod 0 doesn't make a file unreadable for root (CI
    # containers), so the read failure is injected at open() instead - same
    # PermissionError the hook sees for an unreadable file, for any user.
    transcript = make_transcript(tmp_path, [ASSISTANT_ENTRY])

    def unreadable(path, *args, **kwargs):
        raise PermissionError(13, "Permission denied", path)

    monkeypatch.setattr(nr, "open", unreadable, raising=False)
    assert nr.latest_assistant_usage(transcript) == (None, None)


def test_posttooluse_without_file_path_omits_it(monkeypatch, isolate_log):
    run_main(monkeypatch, {"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_input": {"command": "ls"}})
    [record] = read_records(isolate_log)
    assert record["tool_name"] == "Bash"
    assert "file_path" not in record
