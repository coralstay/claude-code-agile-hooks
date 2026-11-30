---
id: DRAFT-13
title: '주석 4절 적용: 소스 · 테스트 94개 파일에 [왜] [동작] [확인] [한계] (source-header decision-1)'
status: Draft
assignee: []
created_date: '2026-11-30T01:02:00Z'
labels:
  - docs
  - format
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
유저(2026-11-30): 모든 소스 · 테스트 파일에 네 가지(왜 만들었나 · 어떻게 동작하나 · 무엇으로 확인했나 · 어디까지이고 한계는)를 주석으로 단다. 규칙은 source-header decision-1 · TASK-44(PR #5 병합): 닫는 헤더 줄 바로 다음 [왜] [동작] [확인] [한계] 4절, lint Q001(4절) · N001(표식 번호) — 기본 경고, --strict 면 오류.
2026-11-30 이 저장소 `source-header lint`: Q001 94건 · N001 1건(hooks/backlog_commit_scope.py 표식 …17 19 18 — TASK-77 때 19 를 18 위에 넣은 실수).
계획: ~/.claude/plans/happy-honking-bird.md 단계 B(저장소별 카드 한 장, agile-hooks 가 첫 번째)

## 범위
- Q001 이 가리키는 소스 · 테스트 파일 94개에 4절. 근거는 해당 카드(Notes · final summary) · decision · README · 테스트 결과
- hooks/backlog_commit_scope.py 표식 18 ↔ 19 순서와 노트 순서 바로잡기(N001)
- source-header TASK-26(이 저장소 소스 3개 design/build-diagrams.py · hooks/conftest.py · install.sh 표식)은 이 카드에서 함께 판단한다 — 표식은 선택이므로 4절만 달고, TASK-26 은 끝나면 source-header 쪽에서 보관

## 비즈니스 규칙
- B1 (AC #1) 4절 내용은 근거가 있는 사실만 쓴다. 근거가 없으면 '[확인] 미검증 — <이유>', '[한계] 알려진 한계 없음(2026-11-30 기준)'
- B2 (AC #2) 주석만 바꾼다 — 코드 줄은 바뀌지 않는다(py 는 ast.dump 동일, sh 는 bash -n)

## 하지 않는 것
md · 설정 파일(pyproject.toml · ci.yml · settings.hooks.json)에 4절, 동작 변경, 다른 저장소
<!-- SECTION:DESCRIPTION:END -->
