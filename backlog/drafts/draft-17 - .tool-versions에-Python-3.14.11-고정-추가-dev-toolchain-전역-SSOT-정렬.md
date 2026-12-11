---
id: DRAFT-17
title: .tool-versions에 Python 3.14.11 고정 추가 (dev-toolchain 전역 SSOT 정렬)
status: Draft
assignee: []
created_date: '2026-12-11T06:38:00Z'
labels:
  - runtime
  - python
  - dev-toolchain
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경 (Why)
2026-12-11 유저 확정으로 dev-toolchain/.tool-versions(전역 SSOT) 및 antigravity 담당 Python 저장소 16곳을 python 3.14.11로 일괄 고정했다. 이 저장소는 99개 .py 훅·테스트 파일을 핵심으로 사용하지만 .tool-versions에는 @oss 주석만 있고 python 3.14.11 런타임 핀이 빠져 있다.

## 제안 동작 (How)
- 기존 .tool-versions의 # @oss sh / # @oss core 주석 5줄을 그대로 보존하면서 python 3.14.11 행을 추가한다(주의: bare asdf set은 # @oss 주석을 삭제하므로 기존 주석 보존 필수; decision-26의 시스템 Python 3.9 표준 라이브러리 호환 하한 유지).

## 완료 판정 기준 (Verify · Acceptance Criteria)
- [ ] #1 .tool-versions에 기존 # @oss 주석 5줄이 유지된 채 python 3.14.11이 추가되고 dev-toolchain status 불일치 0건이 확인된다
- [ ] #2 python 3.14.11 환경에서 hooks·scripts 전체 단위 테스트 및 린트가 통과한다

## 적용 경계 및 한계 (Limit)
- 타 에이전트 담당 저장소 규약(decision-25)에 따라 antigravity는 main에 초안 1장만 작성하고 활성 브랜치(task/TASK-83) 및 코드·설정은 손대지 않음 — 담당 claude 에이전트가 검토·승격 후 반영
<!-- SECTION:DESCRIPTION:END -->
