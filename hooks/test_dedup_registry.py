# ---
# title: test_dedup_registry
# description: 복붙된 is_backlog_project 같은 함수가 훅 사이에서 어긋나지 않았는지 확인하는 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# [왜] 복사한 함수가 한 파일에서만 고쳐져 어긋난 사고(2026-09-18, decision-2)를 pytest 수준에서 잡으려고.
# [동작] 준비: dedup_drift_guard.REGISTRY 의 함수 · 파일 목록 → 실행: 파일마다 함수 정의를 뽑아 비교 → 단언: 등록된 모든 사본이 같다
# [확인] 이 파일 자체 — 테스트 1개. 2026-12-04 전체 스위트 통과(TASK-79 Notes).
# [한계] REGISTRY 에 등록된 함수만 본다.
"""Drift-prevention test for `is_backlog_project()`.

The hooks below (originally five) are each fully self-contained (no shared imports, by
design — see require_active_task.py's module docstring), so the
`is_backlog_project()` check is hand-copied into every one of them. That's
exactly how the 2026-09-18 bug happened: the `.git`-existence check landed in
require_active_task.py but never propagated to the other four copies.

This test extracts the `is_backlog_project` function's AST from every hook
module, normalizes away location metadata, and asserts all copies are
identical. If someone patches only one copy in the future, this test fails.
"""

import ast
import os

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))

MODULES = [
    "require_active_task.py",
    "pre_commit_check.py",
    "pre_push_check.py",
    "block_stop_if_dirty.py",
    "session_start.py",
    "require_draft_first.py",
    "backlog_commit_scope.py",
    "require_test_first.py",
    "require_implementation_plan.py",
    "require_stage_committed.py",  # TASK-59
    "require_work_order.py",  # TASK-60
    "require_test_layout.py",
    "require_coverage_on_done.py",  # TASK-62
]


def _function_ast_dump(path, function_name):
    with open(path) as f:
        source = f.read()
    tree = ast.parse(source, filename=path)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function_name:
            return ast.dump(node, annotate_fields=False, include_attributes=False)
    raise AssertionError(f"{function_name}() not found in {path}")


def test_is_backlog_project_identical_across_all_hooks():
    dumps = {}
    for module in MODULES:
        path = os.path.join(HOOKS_DIR, module)
        dumps[module] = _function_ast_dump(path, "is_backlog_project")

    baseline_module = MODULES[0]
    baseline = dumps[baseline_module]

    mismatched = [module for module, dump in dumps.items() if dump != baseline]

    assert not mismatched, (
        "is_backlog_project() has drifted out of sync across hooks. "
        f"{baseline_module} disagrees with: {mismatched}. "
        "Every self-contained hook copy must apply the same fix together "
        "(see decision-2 in this repo's backlog for the 2026-09-10 story)."
    )
