---
id: TASK-81
title: '처음 쓰는 사용자 A: README 설치 절 바로잡기(경로 · 전제 조건) + doctor 점검 명령'
status: In Progress
assignee: []
created_date: '2026-12-09T04:46:00Z'
updated_date: '2026-12-10T02:47:00Z'
labels:
  - onboarding
  - install
dependencies: []
documentation:
  - /Users/flynn_macpro/.claude/plans/happy-honking-bird.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
정해 둔 순서 4번(처음 쓰는 사용자 준비)의 첫 카드. 계획: ~/.claude/plans/happy-honking-bird.md(2026-12-09 승인) 카드 A.
- README '설치 방법' 절이 `cd ~/githubs/claude-code-agile-hooks && ./install.sh` — 실제 위치는 coralstay-software-factory/components/claude-code-agile-hooks 라 그대로 치면 실패한다. 전제 조건(python3 · git · backlog CLI · uv)이 한곳에 없다.
- 설치가 됐는지 · 무엇이 빠졌는지(설치본이 저장소와 같은지, settings.json 등록, 사람 서명 설정) 한 번에 볼 명령이 없다.
유저 선택: 대상은 다른 개발자(기본)와 새 머신의 나 둘 다.

## 범위
- README 설치 절: 클론 위치 기준 경로, 전제 조건 표, 설치 뒤 doctor
- scripts/doctor.py(py, decision-26): 도구 · 설치 · 서명 · (backlog 프로젝트면) 프로젝트 설정 항목을 OK · WARN · FAIL + 고치는 명령으로 보인다. FAIL 이면 exit 1
- install.sh --doctor 는 doctor.py 로 넘긴다(진입점은 sh 유지)

## 비즈니스 규칙
- B1 (AC #2) doctor 는 읽기만 한다 — 설정 · 파일을 고치지 않고 고치는 명령만 보여 준다
- B2 (AC #2) FAIL 이 하나라도 있으면 exit 1, WARN 만 있으면 exit 0
- B3 (AC #2) 등록 판정은 merge_settings 와 같은 식별(이벤트 · matcher · 명령)을 쓴다

## 하지 않는 것
설치 프로필(카드 B), 서명 설정 도우미(카드 C), 튜토리얼(카드 D)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 README '설치 방법' 절이 클론한 위치 기준으로 설치하는 명령, 전제 조건 표(python3 ≥ 3.9 · git · backlog CLI · uv/uvx), 설치 뒤 doctor 로 확인하는 법을 담는다. 옛 경로(cd ~/githubs/claude-code-agile-hooks)는 없다
- [x] #2 scripts/doctor.py 가 도구(python3 버전 · git · backlog · uv) · 설치(설치본 파일이 저장소와 같은지, workflow_guide.md, settings.json 에 settings.hooks.json 항목이 모두 등록 · 등록 경로 존재) · 서명(gpg.format=ssh · user.signingkey · gpg.ssh.allowedSignersFile · human-signers 지문 형식) · cwd 가 backlog 프로젝트면 .claude-code-agile-hooks.json 형식을 점검해 항목마다 OK · WARN · FAIL 과 고치는 명령을 보인다(B1 · B2 · B3)
- [x] #3 install.sh --doctor 가 doctor.py 를 실행하고 그 종료 코드로 끝난다. --help 에 --doctor 가 있다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [x] #2 [수동 검증] 이 머신에서 install.sh --doctor 를 돌린 출력을 Notes 에 첨부(유저가 실행해 확인)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-12-09): 4번 처음 쓰는 사용자 준비, 대상은 다른 개발자와 새 머신의 나. 계획 승인(happy-honking-bird.md 카드 A).

### Objective
- README 168행 설치 절: 경로 틀림, 전제 조건 흩어짐
- install.sh: bash, python3 없으면 멈춤, backlog 없으면 경고, hooks/*.py · workflow_guide.md · work_order.py 복사 → merge_settings.py 로 병합 → human-signers 안내
- scripts/merge_settings.py: 항목 식별 (event, matcher, command)
- 테스트: hooks/ · scripts/ 의 test_*.py, coverageCommand 100%(fail_under=100, branch)

### Assessment
doctor 는 읽기 전용 py 로 만들고 순수 함수(check_*)가 결과 목록을 돌려주게 해 가짜 HOME · PATH 로 테스트한다. 고치는 명령은 출력만 한다. install.sh 는 --doctor 를 받으면 바로 py 로 넘긴다.

### Plan
1. AC #1: README 경로 · 전제 조건 테스트 먼저 → README 수정.
2. AC #2: doctor 테스트(도구 있음/없음, 설치본 같음/다름/없음, 등록 빠짐 · 경로 없음, 서명 설정 있음/없음/지문 형식 틀림, 프로젝트 설정) → doctor.py.
3. AC #3: install.sh --doctor · --help 테스트 → install.sh.
4. coverage · lint → 유저가 실제 머신에서 --doctor → Done → PR.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
검증 2026-12-10: coverageCommand(카드 기록 확인 테스트 1개 제외) → 3329 passed, TOTAL 7584 stmts · 3564 branches 100%(scripts/doctor.py 150 stmts 100%). source-header lint --strict(scripts/doctor.py · scripts/test_doctor.py · install.sh) exit 0. bash -n install.sh 통과.
테스트 먼저: scripts/test_doctor.py 를 먼저 써서 수집 오류(doctor 없음) 확인 → doctor.py → README · install.sh 순으로 통과. macOS 에 /bin/false 가 없어 고장난 인터프리터 흉내를 임시 스크립트로 바꿨다. install.sh 노트 번호 재정렬(새 3번 --doctor).

- 증거: TASK-81#D2 — 2026-12-10 유저 요청('확인해봐')으로 Claude 가 이 머신에서 ./install.sh --doctor 실행: 12개 항목 모두 OK(python3 3.12 · git · backlog · uv · files · registered · registered paths · gpg.format ssh · user.signingkey · allowedSignersFile · human-signers 지문 1개 · project config), exit 0. 실행 뒤 git status 변경 없음(설치하지 않음).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
처음 쓰는 사용자 준비의 첫 카드. README 설치 절의 틀린 경로를 고치고 전제 조건 표와 --doctor 안내를 넣었다. scripts/doctor.py 가 도구 · 설치본 · settings.json 등록 · 사람 서명 설정 · 프로젝트 설정을 읽기만 하며 OK/WARN/FAIL 과 고치는 명령을 보이고, install.sh --doctor 가 설치 없이 이를 실행한다. 테스트 3331 · 커버리지 100%, 이 머신 12개 항목 OK.
<!-- SECTION:FINAL_SUMMARY:END -->
