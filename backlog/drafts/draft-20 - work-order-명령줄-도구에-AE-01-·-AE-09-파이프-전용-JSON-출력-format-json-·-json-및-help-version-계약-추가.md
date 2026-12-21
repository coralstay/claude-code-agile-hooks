---
id: DRAFT-20
title: >-
  work-order 명령줄 도구에 AE-01 · AE-09 파이프 전용 JSON 출력(--format json · --json) 및
  --help/--version 계약 추가
status: Draft
assignee: []
created_date: '2026-12-17T05:27:00Z'
labels:
  - cli
  - pipe
  - ae-09
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
배경: engineering-baselines 문서(docs/cli-standards/02-agent-ergonomic-cli-spec.md)에 명령줄 도구 간 파이프 전용 통신 불변식(AE-09)과 자동 검증 게이트(FF-08 정적 추상 구문 트리 검사, CLI-06 블랙박스 파이프 JSON/NDJSON 검사)가 도입되었다.

목표(커밋 1건 단위):
1. scripts/work_order.py에 --format {text,json} · --json 옵션과 --help/-V/--version 옵션을 추가한다.
2. --format json / --json 지정 시 표준 출력(stdout)으로 AE-01 5키 봉투(schema_version: 1, tool: 'work-order', command: 'work-order', verdict: 'PASS'|'FAIL', summary, items)와 위상 정렬 단계 목록·입력 해시를 RFC 8259 UTF-8 JSON으로 방출하고, 오류·순환 의존 진단은 표준 오류(stderr) + 종료 코드 1/2로 분리한다.
3. 조기 파이프 종료(SIGPIPE / BrokenPipeError) 시 트레이스백 없이 종료 코드 141로 정리한다.
4. dedup_drift_guard.REGISTRY 정합성과 기존 backlog/work-order.md 쓰기 동작(기본 텍스트 모드)을 보존한다.

검증 기준:
- scripts/test_work_order.py 기존 27건 + JSON 파이프 계약·SIGPIPE·--help/--version 테스트 통과
- ~/githubs/bin/cli-audit ~/githubs/bin/work-order --pipe-probe '<fixture> --format json' --strict 6/6 PASS
- python3 ~/githubs/dev-tools/engineering-baselines/arch-fitness.py --strict (FF-08 포함) 위반 0건
<!-- SECTION:DESCRIPTION:END -->
