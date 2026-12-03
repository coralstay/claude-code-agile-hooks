# ---
# title: test_pre_compact_backup
# description: pre_compact_backup.py 훅의 동작과 경계 조건을 검증하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] pre_compact_backup.py 훅의 규칙이 바뀌어도 기존 동작 · 경계 조건이 깨지지 않았는지 기계로 지키려고. 훅을 만든 이유는 hooks/pre_compact_backup.py
#   의 [왜] 에 있다.
# [동작] 준비: 훅에 넣을 JSON 페이로드(필요하면 임시 git 저장소 · 임시 디렉터리) → 실행: 훅 main 을 직접 부르거나 subprocess 로 실행 → 단언: 종료 코드 ·
#   stderr 사유 · 기록 파일
# [확인] 이 파일 자체 — 테스트 6개. 2026-12-04 전체 스위트 통과(TASK-79 Notes).
# [한계] Claude Code 가 실제로 보내는 페이로드 대신 테스트가 만든 JSON 을 넣는다 — 실제 이벤트 순서 · 필드 변화는 덮지 않는다(설치된 형태의 실행은
#   test_hook_runtime_contract.py 가 일부 본다).
import io
import json
import os

import pytest

import pre_compact_backup as pcb


@pytest.fixture(autouse=True)
def isolate_backup_dir(tmp_path, monkeypatch):
    backup_dir = str(tmp_path / "transcript_backups")
    monkeypatch.setattr(pcb, "BACKUP_DIR", backup_dir)
    yield {"backup_dir": backup_dir}


def run_main(monkeypatch, event):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(event)))
    with pytest.raises(SystemExit) as exc_info:
        pcb.main()
    return exc_info.value.code


def test_backup_transcript_creates_copy(tmp_path, isolate_backup_dir):
    src = tmp_path / "transcript.jsonl"
    src.write_text('{"role": "user", "content": "hi"}\n')

    dest = pcb.backup_transcript(str(src), "session-abc")

    assert dest is not None
    assert os.path.isfile(dest)
    assert open(dest).read() == open(src).read()


def test_backup_transcript_missing_file_returns_none(isolate_backup_dir):
    assert pcb.backup_transcript("/no/such/file.jsonl", "session-x") is None


def test_backup_transcript_missing_path_returns_none(isolate_backup_dir):
    assert pcb.backup_transcript(None, "session-x") is None


def test_main_backs_up_transcript_on_precompact(monkeypatch, tmp_path, isolate_backup_dir):
    src = tmp_path / "transcript.jsonl"
    src.write_text('{"role": "assistant"}\n')

    code = run_main(
        monkeypatch,
        {"hook_event_name": "PreCompact", "session_id": "s1", "transcript_path": str(src)},
    )
    assert code == 0
    backups = os.listdir(isolate_backup_dir["backup_dir"])
    assert len(backups) == 1
    assert backups[0].startswith("s1-")


def test_main_exits_cleanly_on_malformed_stdin(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
    with pytest.raises(SystemExit) as exc_info:
        pcb.main()
    assert exc_info.value.code == 0


def test_main_exits_cleanly_without_transcript_path(monkeypatch, isolate_backup_dir):
    code = run_main(monkeypatch, {"hook_event_name": "PreCompact", "session_id": "s2"})
    assert code == 0
    assert not os.path.isdir(isolate_backup_dir["backup_dir"])
