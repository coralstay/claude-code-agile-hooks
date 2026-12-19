---
title: tutorial
description: 처음 쓰는 사용자를 위한 agile-hooks 연습 저장소(샌드박스) 생성 및 3대 막힘 장면 따라 하기 튜토리얼
authors: [coralstay]
license: AGPL-3.0-only
status: draft
task: TASK-84
created_date: '2026-12-11'
updated_date: '2026-12-19'
---
<!--
[왜] 실제 작업 저장소에서 훅이 막히는 장면을 처음 겪으면 당황할 수 있어, 버려도 되는 연습 저장소에서 3대 막힘(계획 서명·테스트 선행·Done 전 푸시)을 안전하게 체험하는 문서가 필요하다(TASK-84).
[동작] scripts/make_tutorial_sandbox.py 실행부터 카드 조회, Plan-Approved 서명, task 브랜치 생성, 테스트 선행, 구현, Done 전환, push까지의 순서를 단계별 명령과 실제 훅 출력 인용으로 안내한다.
[확인] scripts/test_make_tutorial_sandbox.py가 문서 절 순서, 실제 훅 출력 인용 일치(B3), README 링크를 자동 검증한다.
[한계] Claude 세션을 자동 실행하지 않으며 사용자가 직접 터미널에서 따라 진행해야 한다.
-->

# 튜토리얼: 카드 한 장을 처음부터 끝까지

버려도 되는 연습 저장소(샌드박스)에서 카드 한 장을 착수부터 push까지 진행해 봅니다. 중간에 훅이 **일부러 세 번
막도록** 했습니다. 막혔을 때 메시지를 읽고 푸는 법을 익히는 것이 목적입니다. 30분 정도 걸립니다.

## 0. 준비

- agile-hooks를 `backlog` 이상 프로필로 설치하고 `./install.sh --doctor`가 FAIL 없이 끝나야 합니다
  ([설치 방법](GUIDE.md#설치-방법)).
- 사람 서명이 설정돼 있어야 합니다. 처음이면 `python3 scripts/setup_signing.py`로 확인하세요.
- `backlog` CLI와 `uv`(uvx)가 필요합니다.

> **safety 프로필만 쓰는 경우**: 이 튜토리얼은 카드 워크플로(backlog 프로필)용입니다. safety 훅은 카드 없이도
> 동작합니다 — 예를 들어 Claude 세션에서 `rm -rf ~` 같은 위험 명령이나 `.env` 같은 비밀 파일 읽기를 시키면 훅이
> 막고 이유를 보여 줍니다. 따로 연습할 저장소는 필요 없습니다.

## 1. 샌드박스 만들기

이 저장소(claude-code-agile-hooks) 폴더에서:

```bash
python3 scripts/make_tutorial_sandbox.py ~/agile-tutorial
```

원격 없는 git 저장소가 생기고, 그 안에 작은 함수 `src/greet.py`와 테스트, 프로젝트 설정
`.claude-code-agile-hooks.json`, 카드 `TUT-1`(To Do)이 커밋돼 있습니다. 이미 파일이 있는 경로에는 만들지 않습니다.

## 2. Claude 세션을 열고 카드 읽기

```bash
cd ~/agile-tutorial && claude
```

Claude에게 "TUT-1 카드를 읽어 줘"라고 하면 `backlog task view TUT-1 --plain`으로 카드를 봅니다. 카드에는 계획
(SOAP), 인수 조건(AC) 2개, 비즈니스 규칙 B1, 완료 조건(DoD) 1개가 있습니다.

## 3. 막힘 1 — 서명 없이 시작하기

Claude에게 "TUT-1 시작해"라고 하세요. Claude가 `backlog task edit TUT-1 -s "In Progress"`를 실행하면 훅이 막습니다:

```text
[claude-code-agile-hooks] TUT-1을(를) In Progress로 옮길 수 없습니다 (구현 계획 = SOAP + AC + DoD).
- 계획 승인이 없습니다. HEAD에서 닿는 커밋 중 제목이 정확히 'Plan-Approved: TUT-1'인 커밋이 없습니다. ...
  git commit --allow-empty -S -m "Plan-Approved: TUT-1"
```

**읽는 법**: 계획은 사람이 승인해야 착수할 수 있습니다. 승인은 사람 키로 서명한 빈 커밋입니다. Claude는 이 커밋을
만들지 않습니다. **별도 터미널**에서 계획을 읽고 직접 서명하세요(Claude 세션의 `!` 명령은 AI 키로 서명돼 통과하지
못합니다):

```bash
cd ~/agile-tutorial && git commit --allow-empty -S -m "Plan-Approved: TUT-1"
```

## 4. 착수 — In Progress와 task 브랜치

서명했다고 알려 주면 Claude가 `-s "In Progress"`로 옮기고 `git switch -c task/TUT-1`로 브랜치를 만듭니다.
카드가 In Progress인 동안 커밋은 `task/` 브랜치에서만 되고, 커밋 전에 `testCommand`(pytest)가 통과해야 합니다.
단계마다 커밋하지 않으면 턴을 끝낼 때도 훅이 알려 줍니다.

## 5. 테스트 먼저

이 샌드박스는 `testFirst`가 켜져 있습니다. 테스트에 AC 표식이 없는데 `src/greet.py`부터 고치려 하면 훅이 막고 빠진
표식을 알려 줍니다. Claude에게 테스트부터 쓰게 하세요. 테스트 이름이나 주석에 표식을 넣습니다:

- `TUT-1#1` — 존칭 인사(AC #1), `TUT-1#B1` — 빈 이름이면 ValueError(B1), `TUT-1#2` — 기본은 반말(AC #2)

테스트가 실패하는 것을 본 뒤 커밋합니다(실패 테스트는 커밋 전 검사에 걸리므로, 구현까지 한 번에 커밋해도 됩니다).

## 6. 구현

`src/greet.py`에 `polite` 인자를 더하고 빈 이름 검사를 넣습니다. 테스트가 통과하면 커밋하고 AC를 체크합니다.

## 7. 막힘 2 — 표식이 빠진 채 Done

Claude에게 "TUT-1 완료해"라고 하세요. `backlog task edit TUT-1 -s Done`에서 훅이 막습니다:

```text
[claude-code-agile-hooks] TUT-1을(를) Done으로 옮기기 전에 모든 AC · 비즈니스 규칙 · DoD의 테스트 표식이 먼저 있어야 합니다(테스트 먼저, AC 단위 TDD).
빠진 표식 (testGlobs의 테스트 이름 · 표시 이름 · 주석에 넣으세요):
  - TUT-1#D1  (DoD #1) testCommand 통과 출력을 Notes 에 남긴다
```

**읽는 법**: Done에는 AC뿐 아니라 DoD에도 근거가 필요합니다. 빠진 표식이 무엇인지 목록으로 나옵니다. DoD #1을
확인하는 테스트(예: 카드 Notes에 `passed`가 적혔는지 보는 테스트)에 `TUT-1#D1`을 넣고, 테스트 출력을 Notes에
남긴 뒤(`--append-notes`) 최종 요약(`--final-summary`)과 함께 다시 Done으로 옮깁니다.

## 8. 막힘 3 — Done 전에 push

Done 전에 push부터 해 보면(예: 7을 하기 전에 "push 해 줘"), 훅이 막습니다:

```text
[claude-code-agile-hooks] TUT-1 가 아직 Done 상태가 아닙니다 (현재: In Progress). 완료 처리 후 push하세요.
```

**읽는 법**: task 브랜치는 카드가 Done이고 최종 요약이 있을 때만 push됩니다. Done 뒤에 `git push -u origin task/TUT-1`을
다시 하면 훅은 통과합니다. 샌드박스에는 원격이 없어서 git이 그다음에 실패하는 것은 정상입니다.

## 다 했으면

- 샌드박스는 지워도 됩니다: `rm -rf ~/agile-tutorial`
- 실제 저장소에서는 이 흐름 앞에 `backlog draft create` → 리뷰 → `draft promote`가 붙습니다(샌드박스는 이미 승격된
  카드로 시작했습니다). 규칙 전체는 [README](../README.md)와 [상세 운영 가이드](GUIDE.md)가 기준입니다.
