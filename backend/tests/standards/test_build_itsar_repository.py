import importlib.util
from pathlib import Path

import pytest

from app.parsing.adapters.itsar_adapter import ItsarAdapter, ItsarAdapterInput, build_itsar_artifacts

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "itsar"
SCRIPT_PATH = Path(__file__).resolve().parent.parent.parent / "scripts" / "build_itsar_repository.py"

spec = importlib.util.spec_from_file_location("build_itsar_repository", SCRIPT_PATH)
module = importlib.util.module_from_spec(spec)
assert spec is not None and spec.loader is not None
spec.loader.exec_module(module)


def _load_fixture(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_repository_builder_writes_expected_artifacts(monkeypatch) -> None:
    input_path = FIXTURES_DIR / "itsar_router_sample.md"
    output_dir = Path("virtual-output")
    captured: dict[str, object] = {}

    def fake_write(artifacts, target_dir):
        captured["artifacts"] = artifacts
        captured["target_dir"] = target_dir

    monkeypatch.setattr(module, "write_itsar_artifacts", fake_write)

    artifacts = module.build_repository_from_markdown(
        input_path,
        output_dir,
        standard_name="Indian Telecom Security Assurance Requirements - IP Router",
        version="2.0.0",
        product_name="IP Router",
    )

    assert captured["target_dir"] == output_dir
    assert captured["artifacts"] == artifacts
    assert "standard" in artifacts.standard_payload
    assert artifacts.statistics["requirement_count"] == 5


def test_repository_builder_detects_duplicate_clause_ids() -> None:
    adapter = ItsarAdapter()
    parsed = adapter.parse(
        ItsarAdapterInput(
            standard_name="Indian Telecom Security Assurance Requirements - IP Router",
            version="2.0.0",
            source_path="tests/fixtures/itsar/itsar_router_sample.md",
            source_text=_load_fixture("itsar_router_sample.md"),
            product_name="IP Router",
        )
    )
    artifacts = build_itsar_artifacts(parsed)
    duplicated = artifacts.model_copy(
        update={
            "requirements_payload": (
                artifacts.requirements_payload[0],
                artifacts.requirements_payload[0],
            )
        }
    )

    with pytest.raises(module.ItsarRepositoryBuildError):
        module.validate_itsar_artifacts(duplicated)
