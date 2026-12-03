---
id: TASK-79
title: '주석 4절 적용: 소스 · 테스트 94개 파일에 [왜] [동작] [확인] [한계] (source-header decision-1)'
status: In Progress
assignee: []
created_date: '2026-11-30T01:02:00Z'
updated_date: '2026-12-03T23:32:00Z'
labels:
  - docs
  - format
dependencies: []
documentation:
  - https://github.com/coralstay/source-header/blob/main/README.md
  - >-
    /Users/flynn_macpro/githubs/dev-tools/source-header/backlog/decisions/decision-1
    - 모든-소스-·-테스트-파일은-헤더-바로-아래에-왜-·-동작-·-확인-·-한계-4절을-둔다.md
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

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Q001 이 가리키던 소스 · 테스트 파일 94개가 모두 [왜] [동작] [확인] [한계] 4절을 갖고 'source-header lint --strict' 가 이 저장소에서 exit 0 이다(B1)
- [ ] #2 주석만 바뀌었다: 바뀐 py 파일은 ast.dump 가 변경 전과 같고 sh 파일은 bash -n 이 통과한다(B2)
- [ ] #3 hooks/backlog_commit_scope.py 의 줄 끝 표식이 1~19 위에서 아래로 연속이고 하단 노트가 같은 순서다(N001 없음)
- [ ] #4 4절 적용을 검사하는 테스트가 있다(파일 집합 · 4절 존재 · 코드 무변경, <ID>#n · #Bk 표식)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [ ] #2 4절 중 '미검증' · '알려진 한계 없음'으로 적은 파일 목록을 Notes 에 남긴다
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-11-30): 모든 파일에 왜 · 동작 · 확인 · 한계 4가지 주석. 규칙 먼저(source-header TASK-44, 병합), 저장소마다 카드 한 장 — agile-hooks 가 첫 번째.

### Objective
- source-header lint: Q001 94 · N001 1(backlog_commit_scope.py …17 19 18)
- 소스 44개(hooks/*.py · scripts/*.py · install.sh · design/build-diagrams.py 등), 테스트 50개
- 근거 자료: backlog/tasks(Notes · final summary) · archive · decisions · README '훅 목록' · 각 테스트 파일 docstring
- coverageCommand 100% 게이트, testFirst(sourceGlobs/testGlobs 는 .claude-code-agile-hooks.json)

### Assessment
파일마다 헤더 task 필드와 README 의 그 훅 설명 · 카드 Notes 를 읽어 4절을 쓴다. 양이 커서 묶음(훅 소스 → scripts · 기타 → 테스트)으로 나눠 커밋한다. 코드 무변경은 ast.dump 비교 스크립트로 확인하고, 그 검사를 테스트로 고정한다.

### Plan
1. AC #4 테스트 먼저: 대상 파일 집합에 4절이 있는지, 변경 전 커밋 대비 ast.dump 동일 — 실패 확인.
2. AC #3: backlog_commit_scope.py 표식 · 노트 재번호.
3. AC #1 · #2: 묶음별로 4절 작성 → lint --strict · ast.dump · bash -n → 커밋.
4. coverage 100%, '미검증' 목록 Notes → Done → PR.
<!-- SECTION:PLAN:END -->
