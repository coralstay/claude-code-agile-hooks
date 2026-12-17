#!/usr/bin/env python3
# ---
# title: work_order
# description: 열린 태스크의 병렬·순차 작업 순서를 backlog/work-order.md로 쓰는 스크립트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] 열린 카드가 많아지면 무엇을 동시에, 무엇을 순서대로 해야 하는지 매번 손으로 따져야 했다(TASK-60).
# [동작] 입력: backlog/tasks/*.md 프론트매터의 status · dependencies → 처리: 미완료 카드로 의존 그래프를 만들어 단계별로 나누고 입력 해시를 계산 → 출력:
#   backlog/work-order.md(병렬 · 순차 순서와 해시)
# [확인] scripts/test_work_order.py 27개, 커버리지 100%. 실사용: ~/githubs/bin/work-order 로 모든 백로그 저장소에서 승격 · 착수 전에 돈다.
# [한계] 의존(dependencies)만 보고 우선순위 · 크기는 보지 않는다. 순환 의존이 있으면 순환 하나를 보여 주고 exit 1, 파일을 쓰지 않는다.
"""TASK-60: writes backlog/work-order.md - the order in which the open
tasks of a backlog.md project can be worked on.

Usage: work_order.py [project_dir]     (default: the current directory)

install.sh copies this script next to the hooks
($HOME/.claude/hooks/claude-code-agile-hooks/work_order.py), so in any
project it runs as
`python3 $HOME/.claude/hooks/claude-code-agile-hooks/work_order.py`.

How it works:
- Dependencies are read straight from the `dependencies:` key of each
  backlog/tasks/*.md frontmatter (block list `- TASK-1`, inline
  `[TASK-1, TASK-2]` or `[]`), not from CLI output - the same data
  `backlog task edit --dep` writes, and readable by a hook without a
  subprocess. IDs are compared upper-cased.
- Incomplete = status other than Done (case-insensitive). Only files in
  backlog/tasks/ are read; backlog/completed/ and backlog/archive/ are not.
- A dependency on a task outside the incomplete set counts as satisfied:
  a Done task is finished, and an absent ID (archived, completed/, typo)
  can't hold anything back. Absent IDs are listed in the file so a typo
  stays visible.
- The incomplete tasks are sorted into levels (Kahn): level 1 = no open
  dependency, level n = depends on something at level n-1. Same level =
  parallel, levels run in order. Rows are sorted by level, then by ID in
  natural order (TASK-2 before TASK-10), so the output is deterministic.
- A dependency cycle exits 1 with one cycle listed and writes nothing.
- The first line is `<!-- work-order-hash: <sha256> -->`. The hash covers
  only the incomplete task ID set and each one's dependencies - not
  titles, statuses other than Done, or timestamps - so the hook
  require_work_order.py can tell whether the file is current without
  regenerating it.

parse_frontmatter/parse_task/natural_key/read_tasks/incomplete_tasks/
input_hash are copied verbatim into hooks/require_work_order.py and
registered in dedup_drift_guard.REGISTRY (decision-2, decision-3)."""

import argparse
import hashlib
import json
import os
import re
import sys

CLI_VERSION = "1.0.0"

TASKS_DIR = os.path.join("backlog", "tasks")
WORK_ORDER = os.path.join("backlog", "work-order.md")
KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")
HASH_RE = re.compile(r"^<!-- work-order-hash: ([0-9a-f]{64}) -->$", re.MULTILINE)
NATURAL_RE = re.compile(r"(\d+)")


class CycleError(Exception):
    def __init__(self, cycle):
        super().__init__(" -> ".join(cycle))
        self.cycle = cycle


# --- shared with hooks/require_work_order.py (dedup REGISTRY) ---


def parse_frontmatter(text):
    """The top-level keys of a `---` frontmatter block. Values are strings,
    or lists for block (`- x`) and inline (`[x, y]`) lists. Only what
    backlog.md writes is understood - this is not a YAML parser."""

    def unquote(value):
        if len(value) >= 2 and value[0] == value[-1] == "'":
            return value[1:-1].replace("''", "'")
        if len(value) >= 2 and value[0] == value[-1] == '"':
            return value[1:-1]
        return value

    lines = text.split("\n")
    if lines[0].strip() != "---":
        return {}
    fields = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = KEY_RE.match(line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            if value.startswith("[") and value.endswith("]"):
                inner = value[1:-1].strip()
                fields[key] = [unquote(v.strip()) for v in inner.split(",")] if inner else []
            elif value in (">-", ">", "|", "|-"):
                fields[key] = ""
            else:
                fields[key] = unquote(value)
            continue
        item = line.strip()
        if key is None or not item:
            continue
        if item == "-" or item.startswith("- "):
            if not isinstance(fields[key], list):
                fields[key] = []
            fields[key].append(unquote(item[2:].strip()))
        elif isinstance(fields[key], str):
            fields[key] = (fields[key] + " " + item).strip()
    return fields


def parse_task(text):
    """{id, title, status, deps} of a task file, or None without an id."""
    fm = parse_frontmatter(text)
    task_id = fm.get("id")
    if not isinstance(task_id, str) or not task_id:
        return None
    deps = fm.get("dependencies") or []
    if isinstance(deps, str):
        deps = [deps]
    raw_title = fm.get("title")
    raw_status = fm.get("status")
    title = raw_title if isinstance(raw_title, str) else (" ".join(str(x) for x in raw_title) if isinstance(raw_title, list) else str(raw_title or ""))
    status = raw_status if isinstance(raw_status, str) else (" ".join(str(x) for x in raw_status) if isinstance(raw_status, list) else str(raw_status or ""))
    return {
        "id": task_id.upper(),
        "title": title,
        "status": status,
        "deps": sorted({str(d).upper() for d in deps if d}),
    }


def natural_key(task_id):
    """TASK-2 sorts before TASK-10."""
    return [int(p) if p.isdigit() else p for p in NATURAL_RE.split(task_id)]  # ---- 1


def read_tasks(cwd):
    """{ID: task} for every task file in backlog/tasks/."""
    tasks_dir = os.path.join(cwd, TASKS_DIR)
    try:
        names = sorted(os.listdir(tasks_dir))
    except OSError:
        return {}
    tasks = {}
    for name in names:
        if not name.endswith(".md"):
            continue
        file_path = os.path.join(tasks_dir, name)
        if not os.path.isfile(file_path):
            continue
        try:
            with open(file_path, encoding="utf-8", errors="replace") as f:
                task = parse_task(f.read())
        except OSError:
            continue
        if task:
            tasks[task["id"]] = task
    return tasks


def incomplete_tasks(tasks):
    return {
        task_id: task
        for task_id, task in tasks.items()
        if task["status"].strip().lower() != "done"
    }


def input_hash(incomplete):
    """sha256 over the incomplete task ID set and each one's dependencies."""
    lines = [
        f"{task_id}:{','.join(incomplete[task_id]['deps'])}"
        for task_id in sorted(incomplete, key=natural_key)
    ]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()  # ---- 2


# --- levels / rendering -------------------------------------------------------


def compute_levels(incomplete):
    """Lists of task IDs per level. Raises CycleError on a cycle."""
    open_deps = {
        task_id: {d for d in task["deps"] if d in incomplete}  # ---- 3
        for task_id, task in incomplete.items()
    }
    levels = []
    done = set()
    while len(done) < len(open_deps):
        ready = [t for t, deps in open_deps.items() if t not in done and deps <= done]  # ---- 4
        if not ready:
            raise CycleError(find_cycle(open_deps, done))  # ---- 5
        levels.append(sorted(ready, key=natural_key))
        done.update(ready)
    return levels


def find_cycle(open_deps, done):
    """Every task left over by compute_levels has a dependency that is also
    left over, so following the smallest one must come back around."""
    current = min((t for t in open_deps if t not in done), key=natural_key)  # ---- 6
    path = []
    while current not in path:
        path.append(current)
        current = min((d for d in open_deps[current] if d not in done), key=natural_key)
    return path[path.index(current) :] + [current]


def render(incomplete, all_ids):
    lines = [
        f"<!-- work-order-hash: {input_hash(incomplete)} -->",  # ---- 7
        "# 작업 순서",
        "",
        "`work_order.py`가 backlog/tasks의 의존(`dependencies`)으로 만든 파일이다 — 직접 "
        "고치지 말고 다시 생성한다. 같은 단계의 태스크는 병렬로, 단계는 위에서 아래로 "
        "순차로 진행한다. Done 태스크와 없는 태스크에 대한 의존은 충족된 것으로 본다.",
        "",
    ]
    levels = compute_levels(incomplete)
    if not levels:
        lines.append("미완료 태스크가 없습니다.")
    else:
        lines += ["| 단계 | ID | 제목 |", "|---|---|---|"]
        for n, level in enumerate(levels, 1):
            for task_id in level:
                title = incomplete[task_id]["title"].replace("|", "\\|")  # ---- 8
                lines.append(f"| {n} | {task_id} | {title} |")
    absent = sorted(
        {d for task in incomplete.values() for d in task["deps"] if d not in all_ids},
        key=natural_key,
    )
    if absent:
        lines += [
            "",
            "없는 태스크에 대한 의존(충족으로 간주): " + ", ".join(absent),
        ]
    return "\n".join(lines) + "\n"


def _build_parser():
    parser_kwargs = {"color": False} if sys.version_info >= (3, 14) else {}
    parser = argparse.ArgumentParser(
        prog="work-order",
        description=(
            "work-order — backlog/tasks/*.md 의존 그래프를 위상 정렬(Kahn)해 backlog/work-order.md를 생성합니다.\n\n"
            "Examples:\n"
            "  work-order --dry-run --json .\n"
            "  work-order --dry-run --json . | agent-orchestrator plan --from-stdin --json"
        ),
        epilog=(
            "Exit Codes:\n"
            "  0    정상 완료 또는 계산 성공\n"
            "  1    backlog.md 프로젝트 아님 또는 순환 의존 검출\n"
            "  2    알 수 없는 옵션 또는 인자 오류\n"
            "  141  하류 파이프 조기 종료(SIGPIPE)\n\n"
            "Environment:\n"
            "  NO_COLOR   비어 있지 않은 값 설정 시 ANSI 제어문자 출력 금지"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        **parser_kwargs,
    )
    parser.add_argument("project_dir", nargs="?", default=None, help="대상 프로젝트 디렉터리(생략 시 현재 디렉터리)")
    parser.add_argument("--dry-run", action="store_true", help="backlog/work-order.md를 쓰지 않고 계산 결과만 출력")
    parser.add_argument("--format", choices=("text", "json", "ndjson"), default="text", dest="output_format", help="출력 형식 (text | json | ndjson)")
    parser.add_argument("--json", dest="json_output", action="store_true", help="RFC 8259 JSON 파이프 봉투 출력(--format json 단축)")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {CLI_VERSION}")
    return parser


def _emit_pipe_output(cwd, path, incomplete, all_ids, output_format, dry_run):
    levels = compute_levels(incomplete)
    order_hash = input_hash(incomplete)
    absent = sorted(
        {dep for task in incomplete.values() for dep in task["deps"] if dep not in all_ids},
        key=natural_key,
    )
    items = [
        {
            "level": level_index,
            "id": task_id,
            "title": incomplete[task_id]["title"],
            "status": incomplete[task_id]["status"],
            "deps": list(incomplete[task_id]["deps"]),
            "path": path,
            "project_dir": cwd,
        }
        for level_index, level_tasks in enumerate(levels, 1)
        for task_id in level_tasks
    ]
    if output_format == "ndjson":
        for item in items:
            record = {"schema_version": 1, "tool": "work-order", "command": "work-order", "verdict": "PASS", **item}
            print(json.dumps(record, ensure_ascii=False), flush=True)
        return
    payload = {
        "schema_version": 1,
        "tool": "work-order",
        "command": "work-order",
        "verdict": "PASS",
        "summary": {
            "levels": len(levels),
            "tasks": len(items),
            "absent_deps": absent,
            "hash": order_hash,
            "dry_run": dry_run,
            "project_dir": cwd,
            "output_path": path,
        },
        "items": items,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _emit_error(message, output_format, summary_extra):
    try:
        if output_format == "ndjson":
            record = {
                "schema_version": 1,
                "tool": "work-order",
                "command": "work-order",
                "verdict": "FAIL",
                "error": message,
                **summary_extra,
            }
            print(json.dumps(record, ensure_ascii=False), flush=True)
            print(message, file=sys.stderr)
            return 1
        if output_format == "json":
            payload = {
                "schema_version": 1,
                "tool": "work-order",
                "command": "work-order",
                "verdict": "FAIL",
                "summary": {"error": message, **summary_extra},
                "items": [],
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2), flush=True)
            return 1
        print(message, file=sys.stderr)
        return 1
    except BrokenPipeError:
        _silence_broken_pipe_stdout()
        return 141


def _render_output_stream(cwd, path, incomplete, all_ids, text, output_format, dry_run):
    if output_format in ("json", "ndjson"):
        _emit_pipe_output(cwd, path, incomplete, all_ids, output_format, dry_run)
        return
    if dry_run:
        sys.stdout.write(text)
        return
    print(f"작성: {path}")


def _silence_broken_pipe_stdout():
    try:
        devnull_fd = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(devnull_fd, sys.stdout.fileno())
        finally:
            os.close(devnull_fd)
    except (OSError, ValueError, AttributeError):
        pass


def main(argv):
    effective_argv = ["--help"] if (argv and argv[0] == "help") else argv
    try:
        parsed = _build_parser().parse_args(effective_argv)
    except SystemExit as exc:
        try:
            sys.stdout.flush()
        except BrokenPipeError:
            _silence_broken_pipe_stdout()
            return 141
        return exc.code if isinstance(exc.code, int) else 2
    output_format = "json" if parsed.json_output else parsed.output_format
    cwd = parsed.project_dir if parsed.project_dir is not None else os.getcwd()
    if not os.path.isfile(os.path.join(cwd, "backlog", "config.yml")):  # ---- 9
        return _emit_error(f"backlog.md 프로젝트가 아닙니다 (backlog/config.yml 없음): {cwd}", output_format, {"project_dir": cwd})
    tasks = read_tasks(cwd)
    incomplete = incomplete_tasks(tasks)
    path = os.path.join(cwd, WORK_ORDER)
    try:
        text = render(incomplete, set(tasks))  # ---- 10
    except CycleError as exc:
        return _emit_error(f"순환 의존이 있어 작업 순서를 만들 수 없습니다: {exc}", output_format, {"cycle": list(exc.cycle)})
    if not parsed.dry_run:
        with open(path, "w", encoding="utf-8") as f:  # ---- 11
            f.write(text)
    try:
        _render_output_stream(cwd, path, incomplete, set(tasks), text, output_format, parsed.dry_run)
        sys.stdout.flush()
    except BrokenPipeError:
        _silence_broken_pipe_stdout()
        return 141
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


# ======== 노트 ========
# 1 자연 정렬 키
#   설명: TASK-2가 TASK-10보다 앞에 오도록 숫자 조각을 int로 비교한다. 출력 순서와 해시 입력 순서가 이 함수에 달려 있어 훅 사본과 글자 그대로 같아야 한다.
#   관련: hooks/require_work_order.py, dedup_drift_guard.REGISTRY, decision-2, decision-3
#   개념: 드리프트 가드
# 2 신선도 해시
#   설명: 미완료 태스크 ID와 의존만 sha256에 넣는다. 제목·시각은 제외해서 사소한 편집으로 work-order.md가 낡은 것으로 판정되지 않는다. 훅이 서브프로세스 없이 같은 값을 다시 계산한다.
#   관련: hooks/require_work_order.py, TASK-60
#   개념: 신선도 해시
# 3 미완료 안의 의존만 열린 의존
#   설명: Done이거나 아예 없는 ID(보관, completed/, 오타)에 대한 의존은 충족된 것으로 본다. 이미 끝난 것이나 존재하지 않는 것이 착수를 막으면 안 된다.
#   개념: 충족된 의존
# 4 단계 계산 (Kahn)
#   설명: 열린 의존이 모두 앞 단계에서 끝난 태스크만 이번 단계에 넣는다. 같은 단계는 병렬, 단계 사이는 순차다.
#   개념: 위상 정렬
# 5 진전 없으면 순환
#   설명: 남은 태스크가 있는데 준비된 것이 하나도 없으면 순환 의존이다. 예외로 올려 파일을 쓰지 않고 끝낸다.
#   개념: 순환 감지
# 6 가장 작은 의존을 따라가면 순환에 닿는다
#   설명: 남은 태스크는 모두 남은 태스크에 의존하므로 항상 같은 선택 규칙으로 따라가면 결정적으로 같은 순환을 보고한다.
#   개념: 결정성
# 7 해시를 첫 줄에 기록
#   설명: 훅이 파일을 다시 생성하지 않고 첫 줄 해시만 읽어 최신 여부를 판단한다. 첫 줄 형식이 훅 정규식과 맞물려 있다.
#   관련: hooks/require_work_order.py HASH_RE
# 8 제목의 파이프 이스케이프
#   설명: 표 셀 안의 `|`가 열 구분으로 읽히지 않게 이스케이프한다.
# 9 백로그 프로젝트가 아니면 exit 1
#   설명: backlog/config.yml이 없는 곳에 work-order.md를 만들지 않는다.
# 10 렌더가 성공한 뒤에만 파일 쓰기
#   설명: 순환이면 CycleError로 여기서 끝나 기존 파일을 건드리지 않는다. 깨진 순서를 쓰느니 아무것도 쓰지 않는다.
#   개념: fail-closed
# 11 항상 통째로 다시 씀
#   설명: 사람이 직접 고치지 않는 생성물이므로 병합 없이 덮어쓴다. 같은 입력이면 같은 출력이라 다시 돌려도 안전하다.
#   개념: 멱등, 생성물
