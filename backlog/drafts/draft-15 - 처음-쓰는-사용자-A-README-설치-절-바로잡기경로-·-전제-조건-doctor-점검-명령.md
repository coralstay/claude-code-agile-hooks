---
id: DRAFT-15
title: '처음 쓰는 사용자 A: README 설치 절 바로잡기(경로 · 전제 조건) + doctor 점검 명령'
status: Draft
assignee: []
created_date: '2026-12-09T04:46:00Z'
labels:
  - onboarding
  - install
dependencies: []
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
