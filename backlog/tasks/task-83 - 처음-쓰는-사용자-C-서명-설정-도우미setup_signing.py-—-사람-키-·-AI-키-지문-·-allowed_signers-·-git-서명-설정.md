---
id: TASK-83
title: >-
  처음 쓰는 사용자 C: 서명 설정 도우미(setup_signing.py) — 사람 키 · AI 키 지문 · allowed_signers ·
  git 서명 설정
status: In Progress
assignee: []
created_date: '2026-12-10T14:05:00Z'
updated_date: '2026-12-11T13:02:00Z'
labels:
  - onboarding
  - signing
dependencies: []
documentation:
  - /Users/flynn_macpro/.claude/plans/happy-honking-bird.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
정해 둔 순서 4번의 세 번째 카드. 계획: ~/.claude/plans/happy-honking-bird.md 카드 C.
사람 서명 게이트(Plan-Approved · Manual-Verified)는 human-signers 지문 · ~/.ssh/allowed_signers · git ssh 서명 설정에 기댄다. README 계획 승인 절에 손으로 하는 법이 흩어져 있고, 하나라도 빠지면 모든 프로젝트에서 -s "In Progress" 가 막힌다(fail-closed). doctor(TASK-81)는 빠진 것을 WARN 으로 알려 주지만 채워 주지는 않는다.

## 범위
- scripts/setup_signing.py(유저가 실행): --human <사람 공개 키> · --ai <AI 공개 키>(선택). 키를 주지 않으면 ~/.ssh/*.pub 와 ssh-agent 키 목록과 지문을 보이고 끝낸다
- 기본은 미리보기: 무엇을 쓸지(human-signers 에 사람 키 지문, allowed_signers 에 human · ai-claude-code 줄, git 전역 gpg.format=ssh · user.signingkey=사람 키 · gpg.ssh.allowedSignersFile) 보이고, --apply 일 때만 쓴다
- AI 키를 Claude 세션에서만 쓰게 하는 ~/.claude/settings.json env 줄은 출력만 한다(쓰지 않음)
- README 계획 승인 절 머리에 '처음 설정' 한 문단 + 이 스크립트, doctor 의 서명 항목 고치는 명령이 이 스크립트를 가리킨다

## 비즈니스 규칙
- B1 (AC #2) 이미 있는 다른 값은 덮지 않는다 — git 설정 값이 다르면 '다름'으로 보이고 건너뛴다. 파일에는 없는 줄만 더한다
- B2 (AC #2) human-signers 에는 사람 키 지문만 넣는다 — --human 과 --ai 가 같은 키면 멈춘다
- B3 (AC #2) --apply 없이는 아무것도 쓰지 않는다

## 하지 않는 것
키 생성 · 키 에이전트(Secretive 등) 설치(안내 링크만), ~/.claude/settings.json 쓰기, ssh-agent 에서 키 내리기(안내만)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 키 없이 실행하면 ~/.ssh/*.pub 와 ssh-agent 키를 지문과 함께 보이고 쓰는 것 없이 끝난다. --human(필수) · --ai(선택)로 키를 주면 human-signers 지문 · allowed_signers 줄(human · ai-claude-code) · git 전역 서명 설정(gpg.format · user.signingkey · gpg.ssh.allowedSignersFile)을 무엇을 쓸지 보여 준다
- [x] #2 --apply 일 때만 쓴다(B3). 이미 같은 값 · 줄은 그대로, 다른 git 설정 값은 '다름'으로 보이고 건너뛰며 파일에는 없는 줄만 더한다(B1). --human 과 --ai 가 같은 키면 아무것도 쓰지 않고 멈춘다(B2). AI 키용 ~/.claude/settings.json env 줄은 출력만 한다
- [x] #3 README 계획 승인 절에 '처음 설정' 문단과 setup_signing.py 사용법이 있고, doctor 의 서명 항목(gpg.format · user.signingkey · allowedSignersFile · human-signers) 고치는 명령이 setup_signing.py 를 가리킨다
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 coverageCommand 100% · source-header lint --strict 출력을 Notes 에 첨부
- [x] #2 [수동 검증] 유저가 이 머신에서 키 없이 · --human/--ai 미리보기로 실행해 출력이 맞는지 확인(이 머신은 이미 설정돼 있어 '이미 같음'이 나와야 한다)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
### Subjective
유저(2026-12-09): 4번 처음 쓰는 사용자 준비. 계획 카드 C — 서명 설정 도우미.

### Objective
- README 계획 승인 절: human-signers(설치 디렉터리, config_guard 가 에이전트 쓰기를 막아 사람이 만든다), ssh-keygen -lf 로 지문, AI 키는 settings.json env 의 GIT_CONFIG_* 로 세션에서만, allowed_signers 에 human · ai-claude-code, git config --global gpg.ssh.allowedSignersFile
- doctor(TASK-81): check_signing 이 gpg.format · user.signingkey · allowedSignersFile · human-signers 를 WARN 으로 알린다
- 지문 형식 SHA256:<base64 43자>

### Assessment
읽기(키 목록 · 지문)와 계획(무엇을 쓸지)을 순수 함수로 두고, --apply 만 파일 · git 설정을 쓴다. git 설정은 GIT_CONFIG_GLOBAL 로 가짜 파일을 줘 테스트한다. 테스트용 키는 ssh-keygen -N '' 로 임시 생성한다.

### Plan
1. AC #1 · #2 테스트(가짜 HOME · GIT_CONFIG_GLOBAL · 임시 키): 목록 모드, 미리보기, --apply, 이미 같음, 다른 값 건너뜀, 같은 키 거부 → setup_signing.py.
2. AC #3: README · doctor 고치는 명령 테스트 → 수정.
3. coverage · lint → 유저 미리보기 실행 확인 → Done → PR.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
검증 2026-12-11: coverageCommand(카드 기록 확인 테스트 제외) → 3351 passed, TOTAL 7767 stmts · 3640 branches 100%(setup_signing.py 106 · 40, doctor.py 100%). source-header lint --strict(setup_signing · test_setup_signing · doctor) exit 0.
테스트 먼저: scripts/test_setup_signing.py 가 setup_signing 모듈이 없어 수집 오류(실패)인 것을 본 뒤 구현.
doctor: 서명 4항목의 고치는 명령을 SIGNING_FIX(setup_signing.py 미리보기)로 바꿨다. human-signers 없음은 기존 테스트(TASK-81)대로 파일 경로를 함께 보인다.

버그 수정 2026-12-11: 이 머신 미리보기에서 allowed_signers 두 줄이 이미 있는데 '추가'로 나왔다. 실제 줄은 이름과 키 사이에 valid-after · valid-before · namespaces 옵션이 있어 줄 전체 비교가 어긋났고, --apply 였다면 기한 없는 줄이 하나 더 붙어 제한이 약해졌을 것이다. 이름 · 키 종류 · 키 본문으로 비교하게 고쳤다(같은 키가 다른 이름이면 '다름', 고치지 않음). 테스트 먼저: test_allowed_signers_with_options_counts_as_present 실패 확인 → 수정 → 통과.
재검증: coverageCommand(카드 기록 확인 테스트 제외) 3353 passed, TOTAL 7784 stmts · 3650 branches 100%(setup_signing.py 123 · 50). source-header lint --strict exit 0.
이 머신 미리보기(Claude 가 읽기 전용으로 실행, 쓰지 않음): 키 없이 → ~/.ssh 공개 키 6개 · ssh-agent 키 4개를 지문과 함께 표시. --human secretive_git_signing.pub --ai secretive_ai_claude_code.pub → human-signers · allowed_signers 2줄 · git 전역 3개 모두 [이미 같음], AI 키 env 줄 출력.

- 증거: TASK-83#D2 — 2026-12-11 유저가 이 머신에서 실행: (1) 키 없이 → ~/.ssh 공개 키 6개 · ssh-agent 키 4개 지문 표시, 쓰지 않음. (2) --human secretive_git_signing.pub --ai secretive_ai_claude_code.pub → human-signers · allowed_signers 2줄(옵션 있는 줄) · git 전역 gpg.format · user.signingkey · gpg.ssh.allowedSignersFile 6항목 모두 [이미 같음], '미리보기입니다 — 아무것도 쓰지 않았습니다', AI 키 env 줄 출력.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
사람 서명 게이트의 처음 설정을 돕는 scripts/setup_signing.py 를 추가했다. 키 없이 실행하면 ~/.ssh · ssh-agent 키를 지문과 함께 보이고, --human [--ai] 로 human-signers 지문 · allowed_signers 줄 · git 전역 ssh 서명 설정을 추가 · 이미 같음 · 다름으로 미리 보이며 --apply 일 때만 없는 것을 더한다. 다른 git 값과 다른 이름의 같은 키는 덮지 않고, 사람 키와 AI 키가 같으면 멈춘다. AI 키 settings.json env 줄은 출력만. 이 머신 미리보기에서 옵션 있는 allowed_signers 줄을 중복 추가하려던 버그를 찾아 이름 · 키 비교로 고쳤다. doctor 서명 항목과 README 계획 승인 절이 이 도우미를 가리킨다. 테스트 3353 · 커버리지 100%.
<!-- SECTION:FINAL_SUMMARY:END -->
