---
id: DRAFT-11
title: backlog 프로젝트에서 task/<ID> 가 아닌 브랜치는 만들 때부터 막는다
status: Draft
assignee: []
created_date: '2026-11-29T08:56:00Z'
labels:
  - hooks
  - branch
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## 배경
2026-11-29 건강 점검 뒤 coralstay-software-factory 에서 build-diagrams.py 권한 변경을 커밋하려고 `git switch -c chore/build-diagrams-exec` 로 브랜치를 만들었다. 브랜치는 만들어졌고, 커밋 단계에서야 pre_commit_check.py 가 "task/TASK-ID 로 전환하세요"로 막았다. 남은 빈 브랜치는 손으로 지웠다.
유저: "브랜치도 못 만들게 애자일 훅 쪽에 드래프트 남겨놔."
지금은 커밋 시점(pre_commit_check.py #10, 접두사 task/ 만 검사)에만 막혀서, 규칙에 어긋나는 브랜치가 먼저 생기고 뒤처리가 남는다.

## 범위(안)
- 대상 저장소(TASK-75 판정)가 backlog 프로젝트일 때 브랜치를 새로 만드는 명령의 새 이름이 `task/` 로 시작하지 않으면 막는다
  - `git switch -c|-C <이름>`, `git checkout -b|-B <이름>`, `git branch <이름>`(목록 · 삭제 · 이름 바꾸기 `-m` 는 별도 판단), `git worktree add -b <이름>`
- 막는 메시지는 "카드를 먼저 만들고 task/<ID> 브랜치를 쓰라"를 안내한다
- 새 훅 또는 pre_git_safety_check 확장 중 어디에 둘지는 계획 단계에서 정한다

## 정할 것(승격 전)
- pre_commit_check #9 처럼 In Progress 카드가 없으면 규칙을 끌지, 항상 켤지
- `task/<ID>` 의 ID 가 실제 카드(In Progress)인지까지 볼지, 접두사만 볼지(지금 커밋 규칙은 접두사만)
- 백로그가 아닌 저장소(.github-profile 등)는 지금처럼 자유

## 하지 않는 것
이미 있는 브랜치로 전환(`git switch <기존>`) 막기, 원격 브랜치 규칙
<!-- SECTION:DESCRIPTION:END -->
