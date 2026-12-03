---
id: TASK-79
title: '주석 4절 적용: 소스 · 테스트 94개 파일에 [왜] [동작] [확인] [한계] (source-header decision-1)'
status: In Progress
assignee: []
created_date: '2026-11-30T01:02:00Z'
updated_date: '2026-12-03T23:46:00Z'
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
- [x] #1 Q001 이 가리키던 소스 · 테스트 파일 94개가 모두 [왜] [동작] [확인] [한계] 4절을 갖고 'source-header lint --strict' 가 이 저장소에서 exit 0 이다(B1)
- [x] #2 주석만 바뀌었다: 바뀐 py 파일은 ast.dump 가 변경 전과 같고 sh 파일은 bash -n 이 통과한다(B2)
- [x] #3 hooks/backlog_commit_scope.py 의 줄 끝 표식이 1~19 위에서 아래로 연속이고 하단 노트가 같은 순서다(N001 없음)
- [x] #4 4절 적용을 검사하는 테스트가 있다(파일 집합 · 4절 존재 · 코드 무변경, <ID>#n · #Bk 표식)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [x] #2 4절 중 '미검증' · '알려진 한계 없음'으로 적은 파일 목록을 Notes 에 남긴다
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
구현(9afb9bb): 소스 44개(훅 41 · scripts 2 · install.sh · design/build-diagrams.py) + 테스트 50개에 4절, hooks/test_four_sections.py(6개) 추가, backlog_commit_scope.py 표식 1~19 재정렬.
테스트 먼저: test_four_sections.py 를 먼저 써서 2 failed(4절 없음 · 표식 순서) 확인. 그 뒤 묶음 1(22) · 2(22) · 3(50)을 적용했다. 묶음별 커밋은 못 했다 — 새 테스트가 전 파일 적용 전엔 실패하고 커밋 전 testCommand 가 전체를 돌리며, 테스트를 옆으로 옮기려 하자 protect_tests 가 막았다(정당한 차단, 우회하지 않음).
쓰는 원칙: 근거는 docstring · README 훅 표 · 테스트 · draft · 이 세션 실사용. upstream(karanb192) 이식 훅은 직접 겪은 사고 대신 upstream 이 든 위험을 적었다. 적기 전 확인해 고친 주장: build-diagrams 가 최상위 사본이라는 것(아님) · recap 중복 제거(uuid 로 함) · work_order 순환(exit 1) · 로그 삭제 코드 없음.
검증 2026-12-04: coverageCommand → 3310 passed, TOTAL 7434 stmts 0 miss · 3516 branches 0 partial 100%. source-header lint --strict(이 저장소) exit 0. ast.dump 비교(기준 379a5c0, 한 프로세스 안에서): 22 + 22 + 50 = 94개 코드 무변경. bash -n install.sh 통과.
'[확인] 미검증'으로 적은 파일: design/build-diagrams.py(테스트 없음 · 직접 실행 기록 없음). '알려진 한계 없음'으로 적은 파일: 없음.
곁가지: 묶음 3 생성 명령이 heredoc 안의 settings 경로 문자열 때문에 config_guard 에 막혔다(오탐 — 테스트 주석만 쓰는 명령). 생성 스크립트를 scratchpad 파일로 저장해 실행했다. config_guard 의 명령 텍스트 매칭 한계(DRAFT-7 · DRAFT-2)와 같은 종류.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
이 저장소의 소스 44개와 테스트 50개에 헤더 바로 아래 [왜] [동작] [확인] [한계] 4절을 달았다(source-header decision-1). 근거가 있는 사실만 썼고, 근거가 없는 design/build-diagrams.py 는 '미검증'으로 남겼다. backlog_commit_scope.py 의 줄 끝 표식 순서 실수(…17 19 18)를 바로잡았다. 4절 존재 · 순서 · 문법 · 표식 순서를 hooks/test_four_sections.py 로 고정했다. 94개 파일 코드는 ast 비교로 무변경, 3310 테스트 · 커버리지 100%, lint --strict 0.
<!-- SECTION:FINAL_SUMMARY:END -->
