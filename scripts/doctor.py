#!/usr/bin/env python3
# ---
# title: doctor
# description: claude-code-agile-hooks 설치 상태(도구 · 설치본 · settings.json 등록 · 사람 서명 설정 · 프로젝트 설정)를 읽기만 하며 점검해 OK · WARN · FAIL 과 고치는 명령을 보이는 스크립트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# task: TASK-81
# created_date: '2026-12-10'
# updated_date: '2026-12-10'
# ---
# [왜] 처음 받은 사람이 설치가 됐는지 · 무엇이 빠졌는지(설치본이 저장소와 같은지, settings.json 등록, 사람 서명 설정)
#   알 방법이 없었다. README 설치 경로도 틀렸었다(TASK-81). 나 자신도 설치본과 저장소가 어긋난 적이 있다(upkeep DRAFT-11).
# [동작] 입력: 저장소(이 파일 위치) · HOME · cwd · PATH · git 설정 → 처리: 도구 · 설치 · 서명 · (backlog 프로젝트면) 프로젝트 설정
#   항목을 읽어 판정 → 출력: 항목마다 `[OK|WARN|FAIL] 이름 — 설명` 과 고치는 명령(`→`), FAIL 이 있으면 exit 1
# [확인] scripts/test_doctor.py(가짜 HOME · 가짜 which/git 설정), install.sh --doctor 테스트. 실제 머신 출력은 TASK-81 Notes.
# [한계] 읽기만 한다 — 아무것도 고치지 않는다. 훅이 실제 Claude Code 세션에서 도는지는 보지 않는다(등록 · 파일만 본다).
#   서명 판정은 설정이 있는지 · 형식만 보고, 키가 실제로 서명할 수 있는지는 시험하지 않는다.
"""Read-only health check for a claude-code-agile-hooks install.

Usage: scripts/doctor.py            (or ./install.sh --doctor)
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
from dataclasses import dataclass

CLI_VERSION = "1.0.0"

import merge_settings

INSTALL_SUBDIR = os.path.join(".claude", "hooks", "claude-code-agile-hooks")
SIGNING_FIX = "scripts/setup_signing.py --human <사람 공개 키> [--ai <AI 공개 키>]  # 미리보기, 쓰려면 --apply"
FINGERPRINT_RE = re.compile(r"^SHA256:[A-Za-z0-9+/]{43}$")
CONFIG_NAMES = (".claude-code-agile-hooks.json", ".claude-rails.json")
INSTALL_FIX = "cd <클론한 claude-code-agile-hooks> && ./install.sh"


@dataclass
class Check:
    name: str
    level: str  # "OK" | "WARN" | "FAIL"
    message: str
    fix: str = ""


def default_python_version():
    """(major, minor) of the python3 on PATH, or None."""
    exe = shutil.which("python3")
    if not exe:
        return None
    out = subprocess.run([exe, "-c", "import sys; print(sys.version_info[0], sys.version_info[1])"],
                         capture_output=True, text=True, check=False)
    parts = out.stdout.split()
    if out.returncode != 0 or len(parts) != 2:
        return None
    return int(parts[0]), int(parts[1])


def default_git_config(key):
    out = subprocess.run(["git", "config", "--global", "--get", key], capture_output=True, text=True, check=False)
    return out.stdout.strip() or None


def check_tools(which=shutil.which, python_version=default_python_version):
    checks = []
    ver = python_version()
    if ver is None or ver < (3, 9):
        found = "없음" if ver is None else f"{ver[0]}.{ver[1]}"
        checks.append(Check("python3", "FAIL", f"python3 3.9 이상이 필요합니다(지금: {found})",
                            "xcode-select --install  # 또는 python.org 설치본"))
    else:
        checks.append(Check("python3", "OK", f"{ver[0]}.{ver[1]}"))
    rules = (("git", "FAIL", "xcode-select --install"),
             ("backlog", "WARN", "npm i -g backlog.md  # backlog 프로필 훅에 필요"),
             ("uv", "WARN", "curl -LsSf https://astral.sh/uv/install.sh | sh  # testCommand 의 uvx 에 필요"))
    for name, level, fix in rules:  # ---- 1
        path = which(name)
        checks.append(Check(name, "OK", path) if path else Check(name, level, f"{name} 가 PATH 에 없습니다", fix))
    return checks


def installed_sources(repo):
    """Paths (relative to repo) that install.sh copies into the install dir."""
    hooks = sorted(f"hooks/{n}" for n in os.listdir(os.path.join(repo, "hooks")) if n.endswith(".py"))
    return [*hooks, "hooks/workflow_guide.md", "scripts/work_order.py"]


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def hook_path(command, home):
    """The script path a registered `python3 <path>` command runs, or None."""
    m = re.match(r"^python3\s+(\S+\.py)$", command.strip())
    return m.group(1).replace("$HOME", home) if m else None


def installed_profile(home):
    """(profile, recorded). install.sh writes the profile file; without a valid one assume personal (old installs registered everything)."""
    path = os.path.join(home, INSTALL_SUBDIR, "profile")
    try:
        with open(path, encoding="utf-8") as f:
            value = f.read().strip()
    except OSError:
        return "personal", False
    return (value, True) if value in merge_settings.PROFILES else ("personal", False)


def check_install(repo, home):
    target = os.path.join(home, INSTALL_SUBDIR)
    settings_path = os.path.join(home, ".claude", "settings.json")
    checks = []
    if not os.path.isdir(target):
        checks.append(Check("install dir", "FAIL", f"{target} 가 없습니다", INSTALL_FIX))
    if not os.path.isfile(settings_path):
        checks.append(Check("settings.json", "FAIL", f"{settings_path} 가 없습니다", INSTALL_FIX))
    if checks:
        return checks
    missing, changed = [], []
    for rel in installed_sources(repo):
        dst = os.path.join(target, os.path.basename(rel))
        if not os.path.isfile(dst):
            missing.append(os.path.basename(rel))
        elif _sha(dst) != _sha(os.path.join(repo, rel)):
            changed.append(os.path.basename(rel))
    if missing:
        checks.append(Check("files", "FAIL", "설치본에 없음: " + ", ".join(missing)
                            + ("; 저장소와 다름: " + ", ".join(changed) if changed else ""), INSTALL_FIX))
    elif changed:
        checks.append(Check("files", "WARN", "설치본이 저장소와 다름: " + ", ".join(changed), INSTALL_FIX))
    else:
        checks.append(Check("files", "OK", "설치본이 저장소와 같습니다"))
    try:
        with open(settings_path, encoding="utf-8") as f:
            raw_settings = json.load(f)
    except (OSError, ValueError) as e:  # ---- 2
        return checks + [Check("settings.json", "FAIL", f"읽을 수 없습니다: {e}", INSTALL_FIX)]
    if not isinstance(raw_settings, dict):
        return checks + [Check("settings.json", "FAIL", "최상위 JSON 객체가 아닙니다", INSTALL_FIX)]
    installed = raw_settings.get("hooks", {})
    if not isinstance(installed, dict):
        return checks + [Check("settings.json", "FAIL", "hooks 필드가 JSON 객체가 아닙니다", INSTALL_FIX)]
    with open(os.path.join(repo, "settings.hooks.json"), encoding="utf-8") as f:
        every = json.load(f)["hooks"]
    profile, recorded = installed_profile(home)
    if not recorded:
        checks.append(Check("profile", "WARN", "설치 프로필 기록이 없습니다 — personal(전부)로 보고 점검합니다",
                            INSTALL_FIX + " --profile <safety|backlog|personal>"))
    table = merge_settings.load_profiles(os.path.join(repo, "profiles.tsv"))
    wanted = merge_settings.filter_hooks(every, table, profile)
    have = set()
    for event, groups in installed.items():
        if not isinstance(groups, list):
            return checks + [Check("settings.json", "FAIL", f"hooks.{event} 항목이 리스트가 아닙니다", INSTALL_FIX)]
        for g in groups:
            if not isinstance(g, dict):
                return checks + [Check("settings.json", "FAIL", f"hooks.{event} 그룹이 객체가 아닙니다", INSTALL_FIX)]
            hook_entries = g.get("hooks", [])
            if not isinstance(hook_entries, list):
                return checks + [Check("settings.json", "FAIL", f"hooks.{event} 내부 hooks가 리스트가 아닙니다", INSTALL_FIX)]
            for h in hook_entries:
                if not isinstance(h, dict):
                    return checks + [Check("settings.json", "FAIL", f"hooks.{event} 훅 항목이 객체가 아닙니다", INSTALL_FIX)]
                have.add((event, g.get("matcher"), merge_settings._canonical(h.get("command"), home)))
    want = {(event, g.get("matcher"), merge_settings._canonical(h["command"], home))
            for event, groups in wanted.items() for g in groups for h in g["hooks"]}
    label = lambda k: f"{k[0]}:{k[1] or '*'}:{os.path.basename(k[2])}"  # noqa: E731
    absent = sorted(label(k) for k in want - have)  # ---- 3
    extra = sorted(label(k) for k in have - want if k[2] and INSTALL_SUBDIR.replace(os.sep, "/") in k[2])
    fix = INSTALL_FIX + f" --profile {profile}"
    if absent:
        checks.append(Check("registered", "FAIL", f"프로필 {profile} 에서 빠진 훅: " + ", ".join(absent), fix))
    elif extra:
        checks.append(Check("registered", "WARN", f"프로필 {profile} 밖인데 등록된 훅: " + ", ".join(extra), fix))
    else:
        checks.append(Check("registered", "OK", f"프로필 {profile} 의 훅이 모두 등록돼 있습니다"))
    ours = [hook_path(c, home) for _, _, c in have if c and INSTALL_SUBDIR.replace(os.sep, "/") in c]
    gone = sorted(p for p in ours if p and not os.path.isfile(p))
    checks.append(Check("registered paths", "FAIL", "등록됐지만 파일이 없음: " + ", ".join(gone),
                        INSTALL_FIX + "  # 그래도 남으면 ~/.claude/settings.json 에서 그 항목을 지운다")
                  if gone else Check("registered paths", "OK", "등록된 훅 파일이 모두 있습니다"))
    return checks


def check_signing(home, git_config=default_git_config):
    checks = []
    fmt = git_config("gpg.format")
    checks.append(Check("gpg.format", "OK", "ssh") if fmt == "ssh" else
                  Check("gpg.format", "WARN", f"ssh 서명이 아닙니다(지금: {fmt or '없음'})",
                        SIGNING_FIX))
    key = git_config("user.signingkey")
    checks.append(Check("user.signingkey", "OK", key) if key else
                  Check("user.signingkey", "WARN", "서명 키가 없습니다",
                        SIGNING_FIX))
    allowed = git_config("gpg.ssh.allowedSignersFile")
    path = os.path.expanduser(allowed.replace("~", home, 1)) if allowed else None
    checks.append(Check("allowedSignersFile", "OK", allowed) if path and os.path.isfile(path) else
                  Check("allowedSignersFile", "WARN", f"allowed_signers 파일이 없습니다(설정: {allowed or '없음'})",
                        SIGNING_FIX))
    signers = os.path.join(home, INSTALL_SUBDIR, "human-signers")
    if not os.path.isfile(signers):
        checks.append(Check("human-signers", "WARN", "사람 키 지문 목록이 없습니다 — Plan-Approved 게이트가 모두 막힙니다",
                            SIGNING_FIX + f"  → {signers}"))
        return checks
    try:
        with open(signers, encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip() and not l.lstrip().startswith("#")]
    except (OSError, UnicodeDecodeError) as e:
        checks.append(Check("human-signers", "FAIL", f"읽을 수 없습니다: {e}", SIGNING_FIX))
        return checks
    bad = [l for l in lines if not FINGERPRINT_RE.match(l)]
    if bad or not lines:
        checks.append(Check("human-signers", "WARN", "지문 형식이 아니거나 비어 있습니다: " + (", ".join(bad) or "(빈 목록)"),
                            SIGNING_FIX + "  # 형식이 틀린 줄은 직접 지운다"))
    else:
        checks.append(Check("human-signers", "OK", f"지문 {len(lines)}개"))
    return checks


def _project_root(cwd):
    path = os.path.abspath(cwd)
    while True:
        if os.path.isdir(os.path.join(path, ".git")):
            return path if os.path.isfile(os.path.join(path, "backlog", "config.yml")) else None
        parent = os.path.dirname(path)
        if parent == path:
            return None
        path = parent


def check_project(cwd):
    root = _project_root(cwd)
    if root is None:
        return []
    path = next((os.path.join(root, n) for n in CONFIG_NAMES if os.path.isfile(os.path.join(root, n))), None)
    if path is None:
        return [Check("project config", "WARN", f"{root} 에 .claude-code-agile-hooks.json 이 없습니다 — 테스트 게이트가 꺼져 있습니다",
                      "README '프로젝트 설정' 예시를 복사해 testCommand 를 적는다")]
    try:
        with open(path, encoding="utf-8") as f:
            config = json.load(f)
    except ValueError as e:
        return [Check("project config", "FAIL", f"{path}: JSON 이 아닙니다({e})", "JSON 문법을 고친다")]
    if not isinstance(config, dict):
        return [Check("project config", "FAIL", f"{path}: 객체가 아닙니다", "{ … } 객체로 쓴다")]
    problems = [k for k in ("testCommand", "coverageCommand") if k in config and not isinstance(config[k], str)]
    if "humanSigners" in config and not isinstance(config["humanSigners"], list):
        problems.append("humanSigners")
    tf = config.get("testFirst")
    if tf is not None and not (isinstance(tf, dict) and all(isinstance(tf.get(k, []), list)
                                                            for k in ("sourceGlobs", "testGlobs"))):
        problems.append("testFirst")
    if problems:
        return [Check("project config", "FAIL", f"{path}: 형식이 틀린 키: " + ", ".join(problems),
                      "README '프로젝트 설정' 형식에 맞춘다")]
    return [Check("project config", "OK", path)]


def _build_doctor_parser():
    parser_kwargs = {"color": False} if sys.version_info >= (3, 14) else {}
    parser = argparse.ArgumentParser(
        prog="agile-hooks-install --doctor",
        description="claude-code-agile-hooks 설치 상태를 읽기 전용으로 점검합니다.",
        **parser_kwargs,
    )
    parser.add_argument("--format", choices=("text", "json", "ndjson"), default="text", dest="output_format")
    parser.add_argument("--json", dest="json_output", action="store_true", help="RFC 8259 JSON 파이프 봉투 출력")
    parser.add_argument("-V", "--version", action="version", version=f"agile-hooks-install {CLI_VERSION}")
    return parser


def _emit_doctor_pipe(checks, output_format):
    fail_count = sum(1 for c in checks if c.level == "FAIL")
    warn_count = sum(1 for c in checks if c.level == "WARN")
    ok_count = sum(1 for c in checks if c.level == "OK")
    verdict = "FAIL" if fail_count else ("WARN" if warn_count else "PASS")
    items = [
        {"name": c.name, "level": c.level, "message": c.message, "fix": c.fix}
        for c in checks
    ]
    if output_format == "ndjson":
        for item in items:
            record = {"schema_version": 1, "tool": "agile-hooks-install", "command": "doctor", "verdict": verdict, **item}
            print(json.dumps(record, ensure_ascii=False), flush=True)
        return
    payload = {
        "schema_version": 1,
        "tool": "agile-hooks-install",
        "command": "doctor",
        "verdict": verdict,
        "summary": {"total": len(checks), "ok": ok_count, "warn": warn_count, "fail": fail_count},
        "items": items,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _emit_doctor_text(checks):
    for c in checks:
        print(f"[{c.level:4}] {c.name} — {c.message}")
        if c.fix and c.level != "OK":
            print(f"       → {c.fix}")


def main(argv=None, *, repo=None, home=None, cwd=None, which=shutil.which,
         python_version=default_python_version, git_config=default_git_config):
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    try:
        parsed = _build_doctor_parser().parse_args([] if argv is None else list(argv))
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    output_format = "json" if parsed.json_output else parsed.output_format
    repo = repo or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    home = home or os.path.expanduser("~")
    cwd = cwd or os.getcwd()
    checks = [*check_tools(which, python_version), *check_install(repo, home),
              *check_signing(home, git_config), *check_project(cwd)]
    try:
        if output_format in ("json", "ndjson"):
            _emit_doctor_pipe(checks, output_format)
        else:
            _emit_doctor_text(checks)
    except BrokenPipeError:
        return 141
    return 1 if any(c.level == "FAIL" for c in checks) else 0  # ---- 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# ======== 노트 ========
# 1 도구별 수준
#   설명: python3 · git 이 없으면 훅 자체가 돌지 않으므로 FAIL, backlog CLI 는 backlog 프로필 훅에만 필요하고 uv 는 testCommand 의 uvx 에만 필요해 WARN 이다.
# 2 settings.json 을 못 읽으면 더 보지 않음
#   설명: 사용자가 손으로 고치다 JSON 을 깨뜨렸을 수 있다. 고치지 않고 FAIL 과 재설치 명령만 보인다.
# 3 등록 판정은 설치 프로필 기준, merge_settings 와 같은 식별
#   설명: 설치 디렉터리의 profile 파일(없으면 personal)로 settings.hooks.json 을 거른 집합과 비교한다. (이벤트, matcher, 명령)으로 보고, 명령은 merge_settings._canonical 로 $HOME 표기를 맞춘다. 빠진 훅은 FAIL, 이 저장소 훅인데 프로필 밖이면 WARN.
#   관련: scripts/merge_settings.py, TASK-81 B3
# 4 FAIL 만 실패
#   설명: WARN(서명 미설정 · 파일이 저장소와 다름 등)은 쓸 수는 있는 상태라 exit 0 이다. 스크립트 · CI 가 종료 코드로 '설치가 깨졌는지'만 볼 수 있게 한다.
#   관련: TASK-81 B2
