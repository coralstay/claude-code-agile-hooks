---
id: DRAFT-15
title: >-
  처음 쓰는 사용자 C: 서명 설정 도우미(setup_signing.py) — 사람 키 · AI 키 지문 · allowed_signers ·
  git 서명 설정
status: Draft
assignee: []
created_date: '2026-12-10T14:05:00Z'
labels:
  - onboarding
  - signing
dependencies: []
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
