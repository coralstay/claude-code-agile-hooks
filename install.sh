#!/bin/bash
# ---
# title: install
# description: 훅 스크립트를 ~/.claude/hooks로 복사하고 설정을 병합하는 설치 스크립트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-12-10'
# ---
# [왜] 훅 스크립트와 설정을 손으로 복사하면 설치본과 저장소가 자주 어긋났다(upkeep DRAFT-11). 다시 돌려도 안전한 설치 한 번으로 맞추려고 만들었다.
# [동작] 입력: 없음(-h 는 사용법) → 처리: hooks/*.py · workflow_guide.md · work_order.py 를
#   ~/.claude/hooks/claude-code-agile-hooks/ 에 복사하고 scripts/merge_settings.py 로 settings.hooks.json 을
#   ~/.claude/settings.json 에 더함 → 출력: 설치 로그, ~/.claude/CLAUDE.md 는 쓰지 않음
# [확인] hooks/test_workflow_guide.py 등이 가짜 HOME 에서 실행해 확인한다(CLAUDE.md 를 쓰지 않음 · 안내문 복사). 실사용: 2026-11-26 유저가
#   설치(TASK-78).
# [한계] 유저가 직접 실행한다(에이전트는 ~/.claude 를 바꾸지 않음). 원격 설치 진입점이라 sh 로 남는다(decision-26). 저장소에서 지운 파일은 설치본에서 지우지 않는다.
# Installs claude-code-agile-hooks globally: copies hook scripts and the workflow guide
# (hooks/workflow_guide.md, printed by session_start.py on every session) to
# ~/.claude/hooks/claude-code-agile-hooks, and merges settings.hooks.json into
# ~/.claude/settings.json additively via scripts/merge_settings.py (other tools' hooks
# are kept, nothing is duplicated). Never writes ~/.claude/CLAUDE.md. Safe to re-run.
set -euo pipefail  # ---- 1

readonly CLI_VERSION="1.0.0"

show_usage() {
  cat <<'EOF'
agile-hooks-install — 애자일·TDD·계획 승인 런타임 훅 설치 및 상태 점검기

Usage:
  agile-hooks-install [--profile safety|backlog|personal]
  agile-hooks-install --doctor [--format text|json|ndjson] [--json]

Examples:
  agile-hooks-install --doctor --json
  agile-hooks-install --doctor --format ndjson | jq .

Options:
  -h, --help                 이 도움말을 출력하고 종료
  -V, --version              도구 이름과 버전(SemVer)을 한 줄로 출력
  --doctor                   설치하지 않고 설치 상태만 읽기 전용 점검(scripts/doctor.py)
  --format text|json|ndjson  --doctor 출력 형식 지정 (기본값: text)
  --json                     RFC 8259 JSON 파이프 봉투 출력 (--format json 단축)
  --profile PROFILE          등록할 훅 묶음 (safety | backlog[기본] | personal)

Notes:
  hooks/*.py, workflow_guide.md, work_order.py를 ~/.claude/hooks/claude-code-agile-hooks/에 복사하고
  settings.hooks.json을 ~/.claude/settings.json에 병합합니다(~/.claude/CLAUDE.md는 수정하지 않음).

Exit Codes:
  0    설치 성공 또는 --doctor 점검 통과
  1    점검 실패(FAIL) 또는 실행 오류
  2    알 수 없는 옵션 또는 잘못된 프로필 인자

Environment:
  NO_COLOR   비어 있지 않은 값 설정 시 ANSI 제어문자 출력 금지
EOF
}

_SRC="${BASH_SOURCE[0]}"
while [ -h "$_SRC" ]; do  # ---- 2
  _DIR="$(cd -P "$(dirname "$_SRC")" && pwd)"
  _SRC="$(readlink "$_SRC")"
  [[ $_SRC != /* ]] && _SRC="$_DIR/$_SRC"
done
REPO_DIR="$(cd -P "$(dirname "$_SRC")" && pwd)"

DOCTOR_MODE=0
DOCTOR_ARGS=()
PROFILE="backlog"
END_OF_OPTS=0
while [ "$#" -gt 0 ]; do
  arg="$1"
  shift
  if [ "$END_OF_OPTS" -eq 1 ]; then
    echo "알 수 없는 옵션: '$arg' (사용법: agile-hooks-install --help)" >&2
    exit 2
  fi
  case "$arg" in
    --) END_OF_OPTS=1 ;;
    -V|--version)
      printf '%s\n' "agile-hooks-install ${CLI_VERSION}"
      exit 0
      ;;
    -h|--help|help)
      show_usage
      exit 0
      ;;
    --doctor)
      DOCTOR_MODE=1
      ;;
    --json)
      DOCTOR_ARGS+=("--json")
      ;;
    --format)
      if [ "$#" -eq 0 ]; then
        echo "오류: --format 값이 필요합니다 (text | json | ndjson)" >&2
        exit 2
      fi
      DOCTOR_ARGS+=("--format" "$1")
      shift
      ;;
    --format=*)
      DOCTOR_ARGS+=("$arg")
      ;;
    --profile)
      if [ "$#" -eq 0 ]; then
        echo "오류: --profile 값이 필요합니다 (safety | backlog | personal)" >&2
        exit 2
      fi
      PROFILE="$1"
      shift
      ;;
    --profile=*)
      PROFILE="${arg#--profile=}"
      ;;
    *)
      echo "알 수 없는 옵션: '$arg' (사용법: agile-hooks-install --help)" >&2
      exit 2
      ;;
  esac
done

if [ "$DOCTOR_MODE" -eq 1 ]; then
  command -v python3 >/dev/null 2>&1 || { echo "python3가 필요합니다" >&2; exit 1; }
  exec python3 "$REPO_DIR/scripts/doctor.py" ${DOCTOR_ARGS[@]+"${DOCTOR_ARGS[@]}"}  # ---- 3
fi
if [ "${#DOCTOR_ARGS[@]}" -gt 0 ]; then
  echo "오류: --json/--format 옵션은 --doctor 모드에서만 지원합니다 (사용법: agile-hooks-install --help)" >&2
  exit 2
fi
case "$PROFILE" in  # ---- 4
  safety|backlog|personal) ;;
  *) echo "알 수 없는 프로필: '${PROFILE}' (safety | backlog | personal)" >&2; exit 2 ;;
esac
TARGET_HOOKS_DIR="$HOME/.claude/hooks/claude-code-agile-hooks"
SETTINGS_FILE="$HOME/.claude/settings.json"
CLAUDE_MD="$HOME/.claude/CLAUDE.md"

command -v python3 >/dev/null 2>&1 || { echo "python3가 필요합니다"; exit 1; }
command -v backlog >/dev/null 2>&1 || echo "경고: backlog CLI가 안 보입니다 (npm i -g backlog.md)"

echo "==> hooks 스크립트 설치: $TARGET_HOOKS_DIR"
mkdir -p "$TARGET_HOOKS_DIR"
cp "$REPO_DIR"/hooks/*.py "$TARGET_HOOKS_DIR/"
echo "    훅 본체 + 테스트(test_*.py)를 같은 디렉토리에 나란히 설치함 (로컬 실제 구성과 동일)"
# TASK-60: 작업 순서 생성기. require_work_order.py가 옆자리의 work_order.py를 안내하므로 같은 곳에 둔다
cp "$REPO_DIR/scripts/work_order.py" "$TARGET_HOOKS_DIR/"
# TASK-76: 워크플로 안내문. session_start.py가 옆자리의 이 파일을 세션마다 additionalContext로 낸다
cp "$REPO_DIR/hooks/workflow_guide.md" "$TARGET_HOOKS_DIR/"
echo "    워크플로 안내문(workflow_guide.md)도 함께 설치함 — session_start 훅이 세션마다 보여 줌"

echo "==> settings.json에 hooks 병합 — 프로필 ${PROFILE} (다른 도구의 훅은 보존)"
python3 "$REPO_DIR/scripts/merge_settings.py" "$SETTINGS_FILE" "$REPO_DIR/settings.hooks.json" --profile "$PROFILE"  # ---- 5
echo "$PROFILE" > "$TARGET_HOOKS_DIR/profile"

# TASK-76: 안내문은 이제 session_start 훅이 낸다. ~/.claude/CLAUDE.md는 쓰지도 지우지도 않고,
# 예전 설치가 붙인 마커 블록이 남아 있으면 안내만 한다(사용자 판단).
MARKER="<!-- CLAUDE-CODE-AGILE-HOOKS:BEGIN -->"
if [ -f "$CLAUDE_MD" ] && grep -q "$MARKER" "$CLAUDE_MD"; then  # ---- 6
  echo "==> 안내: $CLAUDE_MD 에 옛 워크플로 안내문 블록(CLAUDE-CODE-AGILE-HOOKS:BEGIN ~ END)이 남아 있습니다."
  echo "    안내문은 이제 session_start 훅이 세션마다 보여 주므로 이 블록은 직접 지워도 됩니다 (자동으로 고치지 않음)."
fi

# TASK-54: claude-rails에서 claude-code-agile-hooks로 이름이 바뀌었다. 옛 설치 흔적은 안내만 하고
# 절대 직접 고치거나 지우지 않는다(사용자 판단).
LEGACY_MARKER="<!-- CLAUDE-RAILS:BEGIN -->"
if [ -f "$CLAUDE_MD" ] && grep -q "$LEGACY_MARKER" "$CLAUDE_MD"; then  # ---- 7
  echo "==> 안내: $CLAUDE_MD 에 옛 claude-rails 마커 블록(CLAUDE-RAILS:BEGIN ~ END)이 남아 있습니다."
  echo "    안내문은 이제 session_start 훅이 보여 주므로 옛 블록을 직접 지워 주세요 (자동으로 고치지 않음)."
fi
LEGACY_HOOKS_DIR="$HOME/.claude/hooks/claude-rails"
if [ -d "$LEGACY_HOOKS_DIR" ]; then
  echo "==> 안내: 옛 설치본 $LEGACY_HOOKS_DIR 가 남아 있습니다."
  echo "    새 설치본($TARGET_HOOKS_DIR)이 동작하는 것을 확인한 뒤 직접 지워도 됩니다 (자동으로 지우지 않음)."
fi

# TASK-72: 사람 서명 판정은 훅 디렉터리의 사람 키 지문 목록으로 한다. 사람만 만들어야 하므로
# 설치 스크립트는 이 파일을 만들지 않고 안내만 한다.
HUMAN_SIGNERS_FILE="$TARGET_HOOKS_DIR/human-signers"
if [ ! -s "$HUMAN_SIGNERS_FILE" ]; then  # ---- 8
  echo "==> 사람 키 지문 목록 필요: $HUMAN_SIGNERS_FILE 이 없거나 비어 있습니다."
  echo "    이 파일을 만들기 전까지는 모든 프로젝트에서 backlog task edit <ID> -s \"In Progress\"가 막힙니다."
  echo "    사람이 직접 만드세요 (자동으로 만들지 않음, Claude는 이 디렉터리에 쓸 수 없음):"
  echo "      ssh-keygen -lf <사람 공개키 .pub>   # 두 번째 칸 SHA256:... 이 지문"
  echo "      그 SHA256:... 값을 한 줄에 하나씩 $HUMAN_SIGNERS_FILE 에 적기 (빈 줄 · # 주석 허용)"
  echo "    프로젝트 설정의 humanSigners는 더 이상 판정에 쓰지 않습니다."
fi

echo "==> 설치 완료."

# ======== 노트 ========
# 1 엄격 모드
#   설명: -e로 실패 시 즉시 중단, -u로 미설정 변수 참조를 오류로, pipefail로 파이프 중간 실패를 잡는다. 설치가 반쯤 끝난 채 조용히 넘어가 ~/.claude를 어중간한 상태로 남기는 일을 막는다.
# 2 심볼릭 링크 따라가기
#   설명: ~/githubs/bin 같은 심볼릭 링크로 호출돼도 REPO_DIR이 실제 저장소 위치를 가리키게 링크를 끝까지 푼다. 상대 링크는 링크가 있던 디렉터리 기준으로 다시 절대화한다. 안 그러면 hooks/*.py와 scripts/를 못 찾는다.
# 3 --doctor 는 설치 전에 넘김
#   설명: 설치 단계(복사 · 병합)를 하나도 하지 않고 scripts/doctor.py 로 넘겨 그 종료 코드로 끝낸다. 점검은 py(decision-26), 이 진입점은 sh 로 남는다.
#   관련: scripts/doctor.py, TASK-81
# 4 프로필은 설치 전에 확인
#   설명: safety · backlog · personal 밖이면 아무것도 복사 · 병합하지 않고 사용법 오류(2)로 끝낸다. 기본은 backlog(카드 워크플로까지) — 처음 쓰는 사람에게 관측 · 개인 훅을 걸지 않는다.
#   관련: profiles.tsv, scripts/merge_settings.py, TASK-82
# 5 설정 병합 호출
#   설명: settings.hooks.json을 settings.json에 추가 전용으로 병합한다. 다른 도구의 훅은 보존하고 중복은 만들지 않아 재실행해도 안전하다.
#   관련: scripts/merge_settings.py
# 6 옛 안내문 블록 검사
#   설명: 예전 설치가 ~/.claude/CLAUDE.md에 붙인 CLAUDE-CODE-AGILE-HOOKS 마커 블록이 남아 있으면 지워도 된다고 안내만 한다. 안내문은 이제 훅과 함께 설치되는 workflow_guide.md를 session_start 훅이 세션마다 내므로 블록은 낡은 사본일 뿐이다. 사용자의 CLAUDE.md는 쓰지도 지우지도 않는다.
#   관련: hooks/session_start.py, hooks/workflow_guide.md, TASK-76
# 7 옛 claude-rails 흔적 검사
#   설명: 이름 변경(TASK-54) 전 설치가 남긴 마커 블록이 있으면 안내만 출력한다. 사용자의 CLAUDE.md를 자동으로 고치거나 지우지 않는다.
# 8 사람 키 지문 목록 확인
#   설명: 사람 서명 판정에 쓰는 human-signers 파일이 없거나 비어 있으면 만드는 방법만 안내한다. 사람만 만들어야 하는 파일이라 설치 스크립트가 직접 만들지 않는다. 없으면 모든 프로젝트에서 In Progress 전환이 막힌다.
#   관련: TASK-72
