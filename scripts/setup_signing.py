#!/usr/bin/env python3
# ---
# title: setup_signing
# description: 사람 서명 게이트에 필요한 human-signers 지문 · ~/.ssh/allowed_signers 줄 · git 전역 ssh 서명 설정을 미리보기로 보이고 --apply 일 때만 없는 것을 채우는 처음 설정 도우미
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-83
# created_date: '2026-12-11'
# updated_date: '2026-12-11'
# ---
# [왜] Plan-Approved · Manual-Verified 게이트는 human-signers · allowed_signers · git ssh 서명 설정이 모두 맞아야 돌고, 하나라도
#   빠지면 모든 프로젝트의 In Progress 가 막힌다. 손으로 하는 법은 README 계획 승인 절에 흩어져 있었다(TASK-83).
# [동작] 입력: --human <사람 공개 키> [--ai <AI 공개 키>] [--apply], HOME, git 전역 설정 → 처리: 키가 없으면 ~/.ssh/*.pub 와
#   ssh-agent 키를 지문과 함께 보이고 끝. 키가 있으면 항목마다 '추가 · 이미 같음 · 다름'을 판정해 보이고, --apply 면 '추가'만 쓴다
#   → 출력: 항목별 판정, AI 키용 ~/.claude/settings.json env 줄(출력만)
# [확인] scripts/test_setup_signing.py(임시 키 · 가짜 HOME · GIT_CONFIG_GLOBAL). 이 머신 미리보기 출력은 TASK-83 Notes.
# [한계] 키를 만들지 않고, 키 에이전트 설치 · ssh-agent 에서 키 내리기 · settings.json 쓰기는 하지 않는다(안내만).
#   '다름'인 git 값과 파일의 다른 줄은 고치지 않는다 — 사람이 판단한다. 키가 실제로 서명할 수 있는지는 시험하지 않는다.
"""First-time signing setup for the human signature gates.

Usage: scripts/setup_signing.py                                   list keys and fingerprints
       scripts/setup_signing.py --human <pub> [--ai <pub>]        preview what would be written
       scripts/setup_signing.py --human <pub> [--ai <pub>] --apply
"""
import glob
import os
import subprocess
import sys

INSTALL_SUBDIR = os.path.join(".claude", "hooks", "claude-code-agile-hooks")
USAGE = "usage: setup_signing.py [--human <사람 공개 키> [--ai <AI 공개 키>] [--apply]]"


def fingerprint(pub_path):
    """SHA256:… of a public key file, or None when ssh-keygen cannot read it."""
    res = subprocess.run(["ssh-keygen", "-lf", pub_path], capture_output=True, text=True)
    return res.stdout.split()[1] if res.returncode == 0 else None


def _fingerprint_text(line):
    res = subprocess.run(["ssh-keygen", "-lf", "-"], input=line, capture_output=True, text=True)
    return res.stdout.split()[1] if res.returncode == 0 else "?"


def key_body(pub_path):
    """'<type> <base64>' — the part allowed_signers needs (comment dropped)."""
    with open(pub_path, encoding="utf-8") as f:
        return " ".join(f.read().split()[:2])


def git_get(key):
    res = subprocess.run(["git", "config", "--global", "--get", key], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else None


def list_keys(home, agent):
    print("~/.ssh 의 공개 키:")
    for pub in sorted(glob.glob(os.path.join(home, ".ssh", "*.pub"))):
        fp = fingerprint(pub)
        if fp:  # ---- 1
            print(f"  {fp}  {pub}")
    res = agent(["ssh-add", "-L"], capture_output=True, text=True)
    print("ssh-agent 의 키:")
    lines = [l for l in res.stdout.splitlines() if l.strip()] if res.returncode == 0 else []
    for line in lines:
        print(f"  {_fingerprint_text(line)}  {' '.join(line.split()[2:]) or '(설명 없음)'}")
    if not lines:
        print("  (없음 또는 ssh-agent 에 연결되지 않음)")
    print("\n사람 키를 골라 미리보기: scripts/setup_signing.py --human <사람 공개 키> [--ai <AI 공개 키>]")


def _read_lines(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [l.strip() for l in f]
    except OSError:
        return []


def _file_line(path, line):
    return ("이미 같음" if line in _read_lines(path) else "추가"), None


def _signer_entry(line):
    """allowed_signers line -> (principal, '<type> <base64>'); options between them are skipped."""
    parts = line.split()
    for i, token in enumerate(parts[1:-1], 1):
        if token.startswith(("ssh-", "ecdsa-", "sk-")):
            return parts[0], f"{token} {parts[i + 1]}"
    return None, None


def _signer_line(path, line):
    principal, key = _signer_entry(line)
    others = []
    for have in _read_lines(path):
        p, k = _signer_entry(have)
        if k == key and p == principal:  # ---- 2
            return "이미 같음", None
        if k == key:
            others.append(p)
    return ("다름", ", ".join(others)) if others else ("추가", None)


def plan(home, human, ai):
    """[(kind, target, value, state, current)] — state is 추가 · 이미 같음 · 다름."""
    signers = os.path.join(home, INSTALL_SUBDIR, "human-signers")
    allowed = os.path.join(home, ".ssh", "allowed_signers")
    items = [("file", signers, fingerprint(human), _file_line)]
    items.append(("file", allowed, "human " + key_body(human), _signer_line))
    if ai:
        items.append(("file", allowed, "ai-claude-code " + key_body(ai), _signer_line))
    out = [(kind, target, value, *judge(target, value)) for kind, target, value, judge in items]
    for key, value in (("gpg.format", "ssh"), ("user.signingkey", human), ("gpg.ssh.allowedSignersFile", allowed)):
        current = git_get(key)
        state = "추가" if current is None else "이미 같음" if current == value else "다름"  # ---- 3
        out.append(("git", key, value, state, current))
    return out


def apply(items):
    for kind, target, value, state, _ in items:
        if state != "추가":
            continue
        if kind == "git":
            subprocess.run(["git", "config", "--global", target, value], check=True)
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "a", encoding="utf-8") as f:
            f.write(value + "\n")


def _parse(argv):
    opts = {"--human": None, "--ai": None, "--apply": False}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--apply":
            opts[arg] = True
            i += 1
        elif arg in ("--human", "--ai") and i + 1 < len(argv):
            opts[arg] = os.path.abspath(os.path.expanduser(argv[i + 1]))
            i += 2
        else:
            return None
    return opts


def main(argv, *, home=None, agent=subprocess.run):
    home = home or os.path.expanduser("~")
    opts = _parse(argv)
    if opts is None or (opts["--human"] is None and (opts["--ai"] or opts["--apply"])):
        print(USAGE, file=sys.stderr)
        return 2
    if opts["--human"] is None:
        list_keys(home, agent)
        return 0
    human, ai = opts["--human"], opts["--ai"]
    for path in filter(None, (human, ai)):
        if fingerprint(path) is None:
            print(f"공개 키를 읽을 수 없습니다: {path}", file=sys.stderr)
            return 2
    if ai and fingerprint(ai) == fingerprint(human):  # ---- 4
        print("--human 과 --ai 가 같은 키입니다 — 사람 키와 AI 키는 따로 있어야 합니다. 아무것도 쓰지 않았습니다.", file=sys.stderr)
        return 2
    items = plan(home, human, ai)
    for kind, target, value, state, current in items:
        where = f"git 전역 {target}" if kind == "git" else target
        extra = f" (지금: {current} — 고치지 않음)" if state == "다름" else ""  # current: git 값 또는 같은 키를 가진 다른 이름
        print(f"[{state}] {where} ← {value}{extra}")
    if opts["--apply"]:
        apply(items)
        print("썼습니다." if any(s == "추가" for *_, s, _ in items) else "쓸 것 없음 — 모두 이미 같거나 다름(그대로 둠).")
    else:
        print("미리보기입니다 — 아무것도 쓰지 않았습니다. 쓰려면 --apply 를 붙여 다시 실행하세요.")
    if ai:
        print("\nAI 키는 Claude 세션에서만 쓰도록 ~/.claude/settings.json 의 \"env\" 에 직접 넣으세요(이 스크립트는 쓰지 않음):")
        print(f'  "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.signingkey", "GIT_CONFIG_VALUE_0": "{ai}"')
    print("사람 키는 ssh-agent 에서 내려(ssh-add -d) 서명할 때마다 확인받게 두세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# ======== 노트 ========
# 1 읽을 수 없는 .pub 는 건너뜀
#   설명: ~/.ssh 에 깨진 파일이나 공개 키가 아닌 .pub 가 있어도 목록 전체를 멈추지 않는다. 지문을 못 내는 파일은 고를 수 없으니 보이지 않는다.
# 2 allowed_signers 는 이름 · 키로 비교
#   설명: 실제 파일은 이름과 키 사이에 valid-before · namespaces 같은 옵션을 둔다. 줄 전체를 비교하면 이미 있는 키를 '추가'로 보고, 기한 없는 줄을 하나 더 붙여 제한을 약하게 만든다(이 머신 미리보기에서 발견). 같은 이름 · 같은 키면 이미 같음, 같은 키가 다른 이름으로 있으면 다름(고치지 않음).
#   관련: TASK-83 B1
# 3 git 값은 덮지 않음
#   설명: 없으면 '추가', 같으면 '이미 같음', 다르면 '다름'으로 지금 값을 보이고 그대로 둔다. 다른 서명 체계(openpgp 등)를 쓰던 사람의 설정을 조용히 바꾸지 않는다.
#   관련: TASK-83 B1
# 4 사람 키와 AI 키가 같으면 멈춤
#   설명: 같은 키를 human-signers 에 올리면 AI 세션 서명이 사람 서명으로 통과한다. 지문으로 비교하고, 아무것도 쓰기 전에 끝낸다.
#   관련: TASK-83 B2, README 계획 승인 절
