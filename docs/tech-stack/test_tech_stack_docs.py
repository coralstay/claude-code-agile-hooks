#!/usr/bin/env python3
# ---
# title: docs/tech-stack/test_tech_stack_docs
# description: 'claude-code-agile-hooks 기술 스택 검증기(generate_tech_stack_docs.py) 단위 테스트'
# authors: [coralstay, ai-antigravity]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-24'
# updated_date: '2026-12-24'
# ---
# [왜] catalog.json과 생성 문서가 경로·워크플로 변경과 어긋나는 회귀를 차단한다.
# [동작] 스키마·경로 실존·움직이는 참조 차단 및 --check 1:1 일치를 테스트한다.
# [확인] python3 -m unittest docs/tech-stack/test_tech_stack_docs.py -v
# [한계] 오프라인 정합성만 검증하며 외부 URL 응답 코드는 별도 점검 대상이다.
"""claude-code-agile-hooks 기술 스택 추적 문서 검증기 단위 테스트."""

from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Protocol, cast


class GeneratorModuleProtocol(Protocol):
    """동적 적재된 generate_tech_stack_docs 모듈 계약 프로토콜."""

    DEFAULT_CATALOG: Path
    REPO_ROOT: Path

    def validate_catalog(
        self, catalog: dict[str, Any], repo_root: Path
    ) -> list[str]:
        """카탈로그 정합성을 검증한다."""
        ...

    def main(self, argv: Sequence[str] | None = None) -> int:
        """CLI 진입점을 실행한다."""
        ...


def load_generator_module() -> GeneratorModuleProtocol:
    """동일 디렉터리의 generate_tech_stack_docs 모듈을 동적으로 적재한다."""
    generator_path = Path(__file__).resolve().parent / "generate_tech_stack_docs.py"
    module_spec = importlib.util.spec_from_file_location(
        "generate_tech_stack_docs", generator_path
    )
    if module_spec is None or module_spec.loader is None:
        raise RuntimeError(f"Cannot load generator module: {generator_path}")
    loaded_module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(loaded_module)
    return cast(GeneratorModuleProtocol, loaded_module)


generator_module = load_generator_module()


class TechStackDocsTest(unittest.TestCase):
    """기술 스택 생성·검증기의 스키마·경로·워크플로 회귀 테스트 스위트."""

    def _load_catalog(self) -> dict[str, Any]:
        raw_text = generator_module.DEFAULT_CATALOG.read_text(encoding="utf-8")
        loaded: dict[str, Any] = json.loads(raw_text)
        return loaded

    def test_committed_catalog_valid_and_synced(self) -> None:
        """커밋된 catalog.json이 유효하고 생성 문서와 1:1 일치한다."""
        catalog = self._load_catalog()
        errors = generator_module.validate_catalog(
            catalog, generator_module.REPO_ROOT
        )
        self.assertEqual(errors, [])
        self.assertEqual(generator_module.main(["--check"]), 0)

    def test_rejects_moving_ref_and_missing_path(self) -> None:
        """움직이는 브랜치 참조와 미존재 로컬 경로를 거부한다."""
        catalog = copy.deepcopy(self._load_catalog())
        catalog["technologies"][0]["oss_ref"] = "main"
        catalog["technologies"][0]["used_in"].append(
            {"path": "DOES_NOT_EXIST_SENTINEL.txt", "note": "invalid"}
        )
        errors = generator_module.validate_catalog(
            catalog, generator_module.REPO_ROOT
        )
        joined_errors = "\n".join(errors)
        self.assertIn("움직이는 브랜치 참조 금지", joined_errors)
        self.assertIn("존재하지 않는 코드 경로", joined_errors)

    def test_rejects_untracked_workflow_action(self) -> None:
        """워크플로 액션이 누락되면 검증 오류를 반환한다."""
        catalog = copy.deepcopy(self._load_catalog())
        for technology in catalog["technologies"]:
            technology.pop("workflow_actions", None)
        errors = generator_module.validate_catalog(
            catalog, generator_module.REPO_ROOT
        )
        self.assertTrue(any("워크플로 액션 미추적" in text for text in errors))


if __name__ == "__main__":
    unittest.main()
