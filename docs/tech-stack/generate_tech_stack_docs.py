#!/usr/bin/env python3
# ---
# title: docs/tech-stack/generate_tech_stack_docs
# description: 'claude-code-agile-hooks 기술 스택 정본(catalog.json) 마크다운 생성 및 검증 CLI'
# authors: [coralstay, ai-antigravity]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-24'
# updated_date: '2026-12-24'
# ---
# [왜] claude-code-agile-hooks 기술 스택 문서를 수기로 관리하면 경로·워크플로 드리프트가 발생한다.
# [동작] catalog.json에서 스키마·경로·참조·액션을 검증하고 마크다운을 렌더링한다.
# [확인] python3 docs/tech-stack/generate_tech_stack_docs.py --check
# [한계] 오프라인 정합성만 검증하며 외부 URL 응답 코드는 별도 점검 대상이다.
"""claude-code-agile-hooks 기술 스택 추적 허브 생성기 및 오프라인 정합성 검증기."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_TECH_DIR = REPO_ROOT / "docs" / "tech-stack"
DEFAULT_CATALOG = DEFAULT_TECH_DIR / "catalog.json"
CHECK_COMMAND = "python3 docs/tech-stack/generate_tech_stack_docs.py --check"
TEST_COMMAND = "python3 -m unittest docs/tech-stack/test_tech_stack_docs.py -v"

FORBIDDEN_MOVING_REFS = frozenset(
    {
        "main",
        "master",
        "head",
        "develop",
        "development",
        "trunk",
        "latest",
        "canary",
        "next",
        "stable",
        "beta",
        "alpha",
    }
)
GITHUB_BLOB_PATTERN = re.compile(
    r"^https://github\.com/(?P<owner>[^/]+)/(?P<repo>[^/]+)"
    r"/(?:blob|tree)/(?P<ref>[^/]+)/(?P<path>[^#]+)"
)
ACTION_USE_PATTERN = re.compile(
    r"^\s*-?\s*uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+)@([^\s#]+)"
)
REQUIRED_CATALOG_KEYS = (
    "schema_version",
    "repo",
    "license",
    "created_date",
    "updated_date",
    "overview_title",
    "overview_description",
    "domains",
    "technologies",
)
REQUIRED_TECHNOLOGY_KEYS = (
    "id",
    "domain",
    "name",
    "version",
    "category",
    "role",
    "official_doc_root",
    "source_kind",
    "used_in",
    "official_doc_topics",
)


def anchor_slug(heading_text: str) -> str:
    """GitHub 마크다운 헤딩 앵커 슬러그를 생성한다."""
    lowered = heading_text.strip().lower()
    cleaned = re.sub(r"[^\w\s-]", "", lowered, flags=re.UNICODE)
    return cleaned.replace(" ", "-")


def escape_markdown_cell(raw_text: str) -> str:
    """마크다운 표 셀의 파이프와 줄바꿈을 이스케이프한다."""
    return raw_text.replace("|", "\\|").replace("\n", " ").strip()


def format_technology_heading(technology: dict[str, Any]) -> str:
    """기술 상세 카드 제목 문자열을 생성한다."""
    return f"{technology['name']} (`{technology['version']}`)"


def collect_workflow_actions(repo_root: Path) -> set[str]:
    """GitHub Actions 워크플로 파일에서 uses 액션 식별자를 수집한다."""
    workflows_dir = repo_root / ".github" / "workflows"
    found_actions: set[str] = set()
    if not workflows_dir.is_dir():
        return found_actions
    for workflow_file in sorted(workflows_dir.glob("*.yml")):
        for line in workflow_file.read_text(encoding="utf-8").splitlines():
            action_match = ACTION_USE_PATTERN.match(line)
            if action_match is not None:
                found_actions.add(action_match.group(1))
    return found_actions


def validate_used_in_paths(
    tech_id: str,
    used_in_entries: Sequence[dict[str, Any]],
    repo_root: Path,
) -> list[str]:
    """로컬 코드 적용 경로의 실존 여부와 경로 탈출을 검증한다."""
    if not used_in_entries:
        return [f"[{tech_id}] used_in 최소 1건 필요"]
    errors: list[str] = []
    resolved_root_prefix = str(repo_root.resolve()) + "/"
    for usage in used_in_entries:
        relative_path = str(usage.get("path", ""))
        candidate_path = (repo_root / relative_path).resolve()
        if not str(candidate_path).startswith(resolved_root_prefix):
            errors.append(f"[{tech_id}] 경로 탈출 차단: {relative_path}")
        elif not candidate_path.exists():
            errors.append(f"[{tech_id}] 존재하지 않는 코드 경로: {relative_path}")
    return errors


def validate_oss_references(
    tech_id: str,
    technology: dict[str, Any],
) -> list[str]:
    """움직이는 브랜치 이름과 비고정 GitHub 퍼머링크를 차단한다."""
    errors: list[str] = []
    oss_ref = str(technology.get("oss_ref", "")).strip()
    if oss_ref.lower() in FORBIDDEN_MOVING_REFS:
        errors.append(f"[{tech_id}] 움직이는 브랜치 참조 금지: oss_ref={oss_ref}")
    for trace in technology.get("oss_traces", []):
        trace_url = str(trace.get("url", ""))
        blob_match = GITHUB_BLOB_PATTERN.match(trace_url)
        if blob_match is None:
            continue
        if blob_match.group("ref").lower() in FORBIDDEN_MOVING_REFS:
            errors.append(f"[{tech_id}] 움직이는 GitHub 퍼머링크 금지: {trace_url}")
    return errors


def validate_technology_entry(
    technology: dict[str, Any],
    domain_map: dict[str, dict[str, Any]],
    seen_ids: set[str],
    repo_root: Path,
) -> tuple[list[str], set[str]]:
    """개별 기술 항목의 필수 키·경로·참조·워크플로 액션을 검증한다."""
    tech_id = str(technology.get("id", "<missing-id>"))
    errors = [
        f"[{tech_id}] 필수 키 누락: {required_key}"
        for required_key in REQUIRED_TECHNOLOGY_KEYS
        if required_key not in technology
    ]
    if tech_id in seen_ids:
        errors.append(f"[{tech_id}] 중복 기술 ID")
    seen_ids.add(tech_id)
    if str(technology.get("domain", "")) not in domain_map:
        errors.append(f"[{tech_id}] 알 수 없는 domain: {technology.get('domain')}")
    used_in = technology.get("used_in", [])
    errors.extend(validate_used_in_paths(tech_id, used_in, repo_root))
    if not technology.get("official_doc_topics"):
        errors.append(f"[{tech_id}] official_doc_topics 최소 1건 필요")
    errors.extend(validate_oss_references(tech_id, technology))
    covered = {str(action) for action in technology.get("workflow_actions", [])}
    return errors, covered


def validate_catalog(catalog: dict[str, Any], repo_root: Path) -> list[str]:
    """스키마·로컬 경로·참조 고정·워크플로 액션 커버리지를 검증한다."""
    top_errors = [
        f"최상위 필수 키 누락: {required_key}"
        for required_key in REQUIRED_CATALOG_KEYS
        if required_key not in catalog
    ]
    if top_errors:
        return top_errors

    domain_map: dict[str, dict[str, Any]] = {
        str(domain["id"]): domain for domain in catalog["domains"]
    }
    seen_ids: set[str] = set()
    covered_actions: set[str] = set()
    errors: list[str] = []

    for technology in catalog["technologies"]:
        entry_errors, entry_actions = validate_technology_entry(
            technology, domain_map, seen_ids, repo_root
        )
        errors.extend(entry_errors)
        covered_actions.update(entry_actions)

    missing_actions = sorted(collect_workflow_actions(repo_root) - covered_actions)
    errors.extend(f"워크플로 액션 미추적: {action}" for action in missing_actions)
    return errors


def build_overview_header_lines(
    catalog: dict[str, Any],
    technology_count: int,
    topic_count: int,
    trace_count: int,
) -> list[str]:
    """허브 README 상단 머리말과 요약 불릿 줄 목록을 생성한다."""
    repo_label = str(catalog["repo"])
    intro_line = (
        f"이 디렉터리는 `{repo_label}` 저장소에 적용된 전체 기술 스택을 "
        "**우리 코드 → 공식 문서 루트 → 공식 문서 세부 절 → 표준·오픈소스 고정 참조** "
        "4단계로 추적하는 단일 정본 허브입니다."
    )
    stats_line = (
        f"- **단일 정본 데이터**: [`catalog.json`](catalog.json) "
        f"(총 **{technology_count}종 기술** · 공식 문서 세부 절 **{topic_count}건** "
        f"· 표준/오픈소스 고정 참조 **{trace_count}건**)"
    )
    check_line = (
        f"- **자동 무결성 검증**: `{CHECK_COMMAND}` "
        "(로컬 경로 실존 · 움직이는 브랜치 금지 · "
        "워크플로 커버리지 · 마크다운 일치)"
    )
    why_line = (
        f"[왜] {repo_label} 기술 스택을 코드·공식 문서·표준/오픈소스로 1:1 추적한다."
    )
    lines = [
        "---",
        f"title: {catalog['overview_title']}",
        f"description: '{catalog['overview_description']}'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {catalog['license']}",
        "status: draft",
        f"created_date: '{catalog['created_date']}'",
        f"updated_date: '{catalog['updated_date']}'",
        "---",
        "<!--",
        why_line,
        "[동작] catalog.json에서 영역별 문서와 전체 기술 표를 결정론적으로 렌더링한다.",
        f"[확인] {CHECK_COMMAND} 및 {TEST_COMMAND} 실행으로 검증한다.",
        "[한계] 오프라인 정합성만 검증하며 외부 URL 응답 코드는 별도 점검 대상이다.",
        "-->",
        "",
        f"# {catalog['overview_title']}",
        "",
        intro_line,
        "",
        stats_line,
        check_line,
    ]
    for related in catalog.get("related_docs", []):
        lines.append(f"- **연계 문서**: [{related['label']}]({related['path']})")
    return lines


def build_overview_table_lines(
    domains: Sequence[dict[str, Any]],
    technologies: Sequence[dict[str, Any]],
    technologies_by_domain: dict[str, list[dict[str, Any]]],
) -> list[str]:
    """허브 README의 영역별·전체 기술 표 줄 목록을 생성한다."""
    lines = [
        "",
        "---",
        "",
        "## 1. 영역별 상세 추적 문서",
        "",
        "| 영역 문서 | 포함 기술 수 | 다루는 범위 |",
        "| :--- | ---: | :--- |",
    ]
    for domain in domains:
        domain_id = str(domain["id"])
        summary = escape_markdown_cell(str(domain["summary"]))
        count = len(technologies_by_domain[domain_id])
        lines.append(
            f"| [{domain['title']}]({domain['filename']}) | {count} | {summary} |"
        )
    table_header = (
        "| 영역 | 기술 | 버전 / 고정 기준 | "
        "역할 요약 | 공식 문서 | 상세 추적 카드 |"
    )
    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. 전체 기술 스택 한눈에 보기",
            "",
            table_header,
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    domain_map = {str(domain["id"]): domain for domain in domains}
    for technology in technologies:
        domain = domain_map[str(technology["domain"])]
        slug = anchor_slug(format_technology_heading(technology))
        domain_title = escape_markdown_cell(str(domain["title"]))
        tech_name = escape_markdown_cell(str(technology["name"]))
        tech_version = escape_markdown_cell(str(technology["version"]))
        tech_role = escape_markdown_cell(str(technology["role"]))
        doc_root = str(technology["official_doc_root"])
        lines.append(
            f"| {domain_title} | **{tech_name}** | `{tech_version}` | "
            f"{tech_role} | [공식 문서]({doc_root}) | "
            f"[상세 추적]({domain['filename']}#{slug}) |"
        )
    lines.append("")
    return lines


def render_overview_markdown(catalog: dict[str, Any]) -> str:
    """허브 README.md 전체 마크다운 문자열을 렌더링한다."""
    domains: list[dict[str, Any]] = catalog["domains"]
    technologies: list[dict[str, Any]] = catalog["technologies"]
    technologies_by_domain: dict[str, list[dict[str, Any]]] = {
        str(domain["id"]): [] for domain in domains
    }
    for technology in technologies:
        technologies_by_domain[str(technology["domain"])].append(technology)

    topic_count = sum(len(item["official_doc_topics"]) for item in technologies)
    trace_count = sum(len(item.get("oss_traces", [])) for item in technologies)
    lines = build_overview_header_lines(
        catalog, len(technologies), topic_count, trace_count
    )
    lines.extend(
        build_overview_table_lines(domains, technologies, technologies_by_domain)
    )
    return "\n".join(lines)


def build_domain_header_lines(
    catalog: dict[str, Any],
    domain: dict[str, Any],
) -> list[str]:
    """영역별 상세 문서 상단 YAML 머리말과 제목 줄 목록을 생성한다."""
    repo_label = str(catalog["repo"])
    why_line = (
        f"[왜] {domain['title']} 영역의 "
        "기술 근거·코드·공식 문서 참조를 고정한다."
    )
    parent_line = (
        f"> 상위 허브: [{repo_label} 기술 스택 추적 허브](README.md) · "
        "단일 정본: [`catalog.json`](catalog.json)"
    )
    return [
        "---",
        f"title: {repo_label} 기술 스택 — {domain['title']}",
        f"description: '{domain['summary']}'",
        "authors: [coralstay, ai-antigravity]",
        f"license: {catalog['license']}",
        "status: draft",
        f"created_date: '{catalog['created_date']}'",
        f"updated_date: '{catalog['updated_date']}'",
        "---",
        "<!--",
        why_line,
        "[동작] docs/tech-stack/catalog.json에서 영역별 기술 카드를 렌더링한다.",
        f"[확인] {CHECK_COMMAND} 실행으로 1:1 일치를 검증한다.",
        "[한계] 외부 문서 URL 도달 가능성은 오프라인 --check 범위 밖이다.",
        "-->",
        "",
        f"# {domain['title']}",
        "",
        parent_line,
        "",
        str(domain["summary"]),
        "",
    ]


def render_technology_card_lines(technology: dict[str, Any]) -> list[str]:
    """개별 기술 추적 카드 마크다운 줄 목록을 렌더링한다."""
    doc_root = str(technology["official_doc_root"])
    lines = [
        "---",
        "",
        f"## {format_technology_heading(technology)}",
        "",
        f"- **분류**: {technology['category']}",
        f"- **역할**: {technology['role']}",
        f"- **공식 문서 루트**: [{doc_root}]({doc_root})",
    ]
    oss_repo = str(technology.get("oss_repo", "")).strip()
    if oss_repo:
        oss_ref = str(technology.get("oss_ref", "")).strip()
        ref_label = f" (`{oss_ref}`)" if oss_ref else ""
        lines.append(
            f"- **오픈소스 · 표준 저장소**: [{oss_repo}]({oss_repo}){ref_label}"
        )
    else:
        kind = str(technology["source_kind"])
        boundary_note = (
            f"- **소스 공개 경계**: `{kind}` "
            "(공식 표준·규격 또는 플랫폼 내장 — 공식 문서 참조)"
        )
        lines.append(boundary_note)

    lines.extend(
        [
            "",
            "### 1. 우리 코드 적용 지점",
            "",
            "| 경로 | 적용 내용 |",
            "| :--- | :--- |",
        ]
    )
    for usage in technology["used_in"]:
        usage_path = str(usage["path"])
        usage_note = escape_markdown_cell(str(usage["note"]))
        lines.append(f"| [`{usage_path}`](../../{usage_path}) | {usage_note} |")

    lines.extend(
        [
            "",
            "### 2. 공식 문서 세부 절 · 동작 원리",
            "",
            "| 주제 | 공식 문서 | 동작 원리 |",
            "| :--- | :--- | :--- |",
        ]
    )
    for topic in technology["official_doc_topics"]:
        topic_label = escape_markdown_cell(str(topic["topic"]))
        topic_url = str(topic["url"])
        principle = escape_markdown_cell(str(topic["principle"]))
        lines.append(f"| {topic_label} | [링크]({topic_url}) | {principle} |")

    traces = technology.get("oss_traces", [])
    if traces:
        lines.extend(
            [
                "",
                "### 3. 표준 · 오픈소스 고정 참조",
                "",
                "| 항목 | 고정 참조 | 근거 |",
                "| :--- | :--- | :--- |",
            ]
        )
        for trace in traces:
            trace_label = escape_markdown_cell(str(trace["label"]))
            trace_url = str(trace["url"])
            trace_note = escape_markdown_cell(str(trace["note"]))
            lines.append(f"| {trace_label} | [참조]({trace_url}) | {trace_note} |")
    lines.append("")
    return lines


def render_domain_markdown(
    catalog: dict[str, Any],
    domain: dict[str, Any],
    technologies: Sequence[dict[str, Any]],
) -> str:
    """특정 영역의 전체 마크다운 문자열을 렌더링한다."""
    lines = build_domain_header_lines(catalog, domain)
    for technology in technologies:
        lines.extend(render_technology_card_lines(technology))
    return "\n".join(lines)


def build_outputs(catalog: dict[str, Any]) -> dict[str, str]:
    """카탈로그에서 생성할 전체 마크다운 파일 맵을 구성한다."""
    outputs: dict[str, str] = {"README.md": render_overview_markdown(catalog)}
    technologies_by_domain: dict[str, list[dict[str, Any]]] = {
        str(domain["id"]): [] for domain in catalog["domains"]
    }
    for technology in catalog["technologies"]:
        technologies_by_domain[str(technology["domain"])].append(technology)
    for domain in catalog["domains"]:
        domain_id = str(domain["id"])
        outputs[str(domain["filename"])] = render_domain_markdown(
            catalog, domain, technologies_by_domain[domain_id]
        )
    return outputs


def check_outputs(
    output_dir: Path,
    outputs: dict[str, str],
    technology_count: int,
) -> int:
    """디스크의 마크다운과 생성 결과의 1:1 일치를 확인한다."""
    mismatches = [
        str((output_dir / filename).relative_to(REPO_ROOT))
        for filename, expected_text in outputs.items()
        if not (output_dir / filename).is_file()
        or (output_dir / filename).read_text(encoding="utf-8") != expected_text
    ]
    if mismatches:
        for mismatch in mismatches:
            sys.stderr.write(f"[tech-stack DRIFT] {mismatch}\n")
        return 1
    print(
        f"[tech-stack PASS] technologies={technology_count} "
        f"files={len(outputs)} drift=0"
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """CLI 인자를 파싱해 기술 스택 문서를 생성하거나 정합성을 검증한다."""
    parser = argparse.ArgumentParser(
        description="claude-code-agile-hooks 기술 스택 추적 문서 생성 및 검증기"
    )
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_TECH_DIR)
    parser.add_argument(
        "--check",
        action="store_true",
        help="파일을 쓰지 않고 정합성과 1:1 일치만 검증",
    )
    parsed_args = parser.parse_args(argv)

    catalog: dict[str, Any] = json.loads(
        parsed_args.catalog.read_text(encoding="utf-8")
    )
    errors = validate_catalog(catalog, REPO_ROOT)
    if errors:
        for error_message in errors:
            sys.stderr.write(f"[tech-stack ERROR] {error_message}\n")
        return 1

    outputs = build_outputs(catalog)
    if parsed_args.check:
        return check_outputs(
            parsed_args.out_dir, outputs, len(catalog["technologies"])
        )

    parsed_args.out_dir.mkdir(parents=True, exist_ok=True)
    for filename, content in outputs.items():
        (parsed_args.out_dir / filename).write_text(content, encoding="utf-8")
    tech_total = len(catalog["technologies"])
    print(f"[tech-stack GENERATED] technologies={tech_total} files={len(outputs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
