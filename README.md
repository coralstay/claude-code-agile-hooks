# claude-code-agile-hooks

- **소개**: Claude Code 세션에 [Backlog.md](https://github.com/MrLesk/Backlog.md) 애자일 절차·테스트 선행·100% 커버리지·사람 서명 계획 승인·보안 및 푸시 잠금 게이트를 독립 Python 훅으로 강제하는 `coralstay-software-factory` 규율 레이어 엔진입니다.
- **실측 · 특징**: 외부 패키지 없이 Python 3.9 이상 표준 라이브러리 기반 독립 훅 `39개`([`settings.hooks.json`](settings.hooks.json) `11개` 생애주기 이벤트 `58건` 등록), [`profiles.tsv`](profiles.tsv) 3단계 누적 프로필(`safety 10` · `backlog 15` · `personal 14`), 도우미 스크립트 `5개`(`scripts/`), [`pyproject.toml`](pyproject.toml) 줄·분기 커버리지 `100%` 게이트 및 등록·실행 계약 테스트 2종을 포함합니다.
- **설치 · CLI**: `./install.sh [--profile safety|backlog|personal]` · `./install.sh --doctor` · `python3 scripts/setup_signing.py` · `python3 scripts/work_order.py` · `python3 scripts/make_tutorial_sandbox.py` · [상세 운영 가이드 (`docs/GUIDE.md`)](docs/GUIDE.md) · [튜토리얼 (`docs/tutorial.md`)](docs/tutorial.md)
- **설계 · 운영 문서**: [시스템 구성 아키텍처](design/3-아키텍처-설계서/01-시스템-구성.md) · [상세 운영·CLI·훅 가이드](docs/GUIDE.md) · [세션 워크플로 정책](hooks/workflow_guide.md) · [보안·설계 원칙](design/1-제안서/02-원칙.md) · [지속적 통합 (`ci.yml`)](.github/workflows/ci.yml) · [설계 문서 전체 목차](design/README.md) · [기술 스택 8종 추적 허브](docs/tech-stack/README.md)
- **실측 · 근거**: [표준 검증 리포트 (`VERIFICATION.md`)](docs/docsync/VERIFICATION.md) · [참고 문헌 (`부록-참고-문헌.md`)](design/부록-참고-문헌.md) · [미결 사항·보안 한계](design/4-구현-계획서/03-미결-사항.md) · [외부 코드 고지 (`THIRD_PARTY_NOTICES.md`)](THIRD_PARTY_NOTICES.md)

[![CI](https://github.com/coralstay/claude-code-agile-hooks/actions/workflows/ci.yml/badge.svg)](https://github.com/coralstay/claude-code-agile-hooks/actions/workflows/ci.yml)

---

## 1. 핵심 구조

모든 훅은 서로 `import`하지 않는 독립 스크립트(원칙 P-2)로 동작하며, 복붙 공용 함수의 드리프트는 `dedup_drift_guard.py`의 `REGISTRY`로 차단합니다(원칙 P-5). 기계 검증 가능한 절차·품질·안전 게이트는 훅이 강제하고, 백로그 승인(`Plan-Approved: <ID>` 사람 키 서명)과 push·원격 병합 전 리뷰 두 지점만 사람에게 맡깁니다(원칙 P-3).

```mermaid
flowchart LR
    Events["Claude Code 이벤트 11종<br/>SessionStart · PreToolUse · PostToolUse · Stop 등"] --> Bindings["settings.hooks.json (58건 등록)<br/>profiles.tsv 3단계 누적 필터"]
    Bindings --> Safety["safety (10개)<br/>비밀·위험명령·설정·테스트 보호"]
    Bindings --> Backlog["backlog (15개)<br/>드래프트·SOAP·서명·TDD·단계커밋·push 잠금"]
    Bindings --> Personal["personal (14개)<br/>스탠드업·부채·컨텍스트·파이프라인 관측"]
    Session["install.sh · scripts/"] --> Guide["hooks/workflow_guide.md<br/>매 세션 additionalContext 주입"]
```

| 프로필 계층 | 포함 훅 수 | 적용 대상 | 핵심 역할 |
| :--- | :---: | :--- | :--- |
| **`safety`** | 10 | 모든 저장소 | 위험 명령·비밀 파일·자기 설정 변조·가짜 그린·적대적 지시·main 직접 push 차단 |
| **`backlog`** *(기본)* | +15 (누적 25) | `backlog/config.yml` 보유 저장소 | `safety` + 드래프트 경유, SOAP 계획·사람 서명 승인, 테스트 선행·구조, 100% 커버리지, 단계별 커밋, 작업 순서, Done 전 push 차단 |
| **`personal`** | +14 (누적 39) | 작성자·관측 환경 | `backlog` + 세션 로그, 스탠드업, 컨텍스트·실패율 관측, 자동 스테이징, PR 출처 영수증, 최상위 설계 문서 전파 검사 |

---

## 2. 저장소 구조

```text
claude-code-agile-hooks/
├── hooks/                          # 독립 Python 훅 39개 · 단위/계약 테스트 · workflow_guide.md
├── scripts/                        # doctor · merge_settings · setup_signing · work_order · tutorial_sandbox (5개)
├── settings.hooks.json             # Claude Code 11개 이벤트 58건 훅 등록 매니페스트
├── profiles.tsv                    # 39개 훅의 3단계 누적 프로필(safety · backlog · personal) 정의
├── install.sh                      # 훅·안내문 설치, 프로필 전환, --doctor 진단 진입점
├── design/                         # 5권 설계 문서 체계(제안서·요구사항·아키텍처·계획·결과·참고 문헌)
├── docs/                           # GUIDE.md(상세 운영 정본) · tutorial.md · docsync/ 검증 산출물
├── .github/workflows/ci.yml        # ubuntu·macOS × Python 3.11·3.12 테스트 및 100% 분기 커버리지 CI
└── pyproject.toml                  # pytest 수집 경로 및 줄·분기 커버리지 100% 실패 기준
```

---

## 3. 빠른 시작

필수 도구: `python3` 3.9 이상, `git` (미설치 시 `--doctor` `FAIL`), 선택 도구: `backlog` CLI(`npm i -g backlog.md`), `uv`(`uvx`) (미설치 시 `WARN`).

```bash
# 1) 저장소 클론 위치에서 설치 및 읽기 전용 진단 (기본 프로필: backlog)
git clone https://github.com/coralstay/claude-code-agile-hooks.git
cd claude-code-agile-hooks && ./install.sh
./install.sh --doctor

# 2) 프로필 전환 (safety | backlog | personal — 프로필 밖 등록은 자동 정리)
./install.sh --profile safety

# 3) 사람 서명 키·allowed_signers 처음 설정 확인 및 적용
python3 scripts/setup_signing.py
python3 scripts/setup_signing.py --human ~/.ssh/<사람 키>.pub --ai ~/.ssh/<AI 키>.pub --apply

# 4) 연습 저장소(샌드박스) 생성 후 튜토리얼(docs/tutorial.md) 체험
python3 scripts/make_tutorial_sandbox.py ~/agile-tutorial

# 5) 저장소 자체 테스트 및 줄·분기 100% 커버리지 검증
uvx --with pytest-cov --with pytest-xdist pytest -q -n auto --cov
```

---

## 4. 문서 지도

| 문서 | 경로 | 내용 |
| :--- | :--- | :--- |
| **상세 운영·CLI·훅 가이드** | [`docs/GUIDE.md`](docs/GUIDE.md) | 39개 훅 58건 생애주기 전체 표, 설치·프로필·서명·SOAP·TDD·테스트 구조·100% 커버리지·단계별 커밋·대상 저장소 판정·설계 전파 규칙 정본 |
| **처음 쓰는 사용자 튜토리얼** | [`docs/tutorial.md`](docs/tutorial.md) | 일회용 샌드박스에서 3대 막힘(계획 서명·테스트 선행·Done 전 push)을 체험하는 단계별 실습 |
| **세션 워크플로 안내문** | [`hooks/workflow_guide.md`](hooks/workflow_guide.md) | `session_start.py`가 매 세션 `additionalContext`로 주입하는 짧은 워크플로·저장소 담당 요약 |
| **아키텍처 · 시스템 구성** | [`design/3-아키텍처-설계서/01-시스템-구성.md`](design/3-아키텍처-설계서/01-시스템-구성.md) | 훅의 3가지 성격(절차 강제 · 품질/안전 게이트 · 기록/관측) 및 분류 다이어그램 |
| **보안 · 설계 원칙** | [`design/1-제안서/02-원칙.md`](design/1-제안서/02-원칙.md) | 불변 설계 원칙 P-1~P-5(독립성, 사람 판단 2지점, 문자열 매칭 한계, REGISTRY 드리프트 차단) |
| **미결 사항 · 보안 한계** | [`design/4-구현-계획서/03-미결-사항.md`](design/4-구현-계획서/03-미결-사항.md) | 문자열 우회, `session_id` 경로 조작, 시스템 콜 샌드박스 등 미결 항목 Q-1~Q-14 |
| **설계 문서 전체 목차** | [`design/README.md`](design/README.md) | 5권 설계 문서(제안서·요구사항·아키텍처·구현 계획·결과 보고서) 목차 |
| **지속적 통합 워크플로** | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | ubuntu·macOS × Python 3.11·3.12 정적 검사 및 100% 커버리지 게이트 |
| **표준 검증 리포트** | [`docs/docsync/VERIFICATION.md`](docs/docsync/VERIFICATION.md) | `docsync` 단일 사실 원장(`facts.v1.json`) 기반 검증 요약 |
| **참고 문헌** | [`design/부록-참고-문헌.md`](design/부록-참고-문헌.md) | 문자열 거부 목록 취약성(`arXiv:2606.15549`), 커널 격리(`arXiv:2605.26298`) 등 외부 문헌 `[H1]`~`[H5]` |
| **기술 스택 추적 허브** | [`docs/tech-stack/README.md`](docs/tech-stack/README.md) | 8종 기술 스택·공식 문서·표준/오픈소스 추적 지도 |

---

## 5. 적용 경계 및 라이선스

- **문자열 매칭 경계 (원칙 P-4)**: 훅은 도구 호출 명령 문자열과 파일 경로까지만 검증합니다. `bash -c`·`eval`·외부 스크립트 경유 간접 실행이나 `backlog` MCP 서버·웹 UI를 통한 상태 변경, 커널 시스템 콜 수준 격리는 범위 밖이며 Claude Code `permissions.deny` 및 운영체제 샌드박스와 조합해 사용해야 합니다.
- **세션 `cwd` 판정 잔여 훅 및 호환**: Bash·Edit/Write 주요 게이트는 대상 저장소 기준으로 fail-closed 판정하나, `pre_push_coverage_check.py`·`require_design_propagation.py`·`pre_git_safety_check.py`·`dedup_drift_guard.py`는 세션 `cwd` 기준을 유지합니다. 옛 이름 `claude-rails` 시절 설정 파일(`.claude-rails.json`) 호환을 유지합니다.
- **라이선스**: 저장소 전체에 [GNU AGPL-3.0-only](LICENSE)([원문](https://www.gnu.org/licenses/agpl-3.0.html))가 적용됩니다. MIT 라이선스로 포팅한 외부 훅의 원 저작권 고지와 파일 목록은 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)에 있습니다. 외부 포팅 코드를 제외한 단독 저작 부분은 별도 상용 듀얼 라이선스 협의(GitHub Issue)가 가능하며, 기여자는 AGPL-3.0-only 및 상용 라이선스 양쪽 배포 권리 허여에 동의한 것으로 봅니다.
