from pathlib import Path

import pytest

from app.core.exceptions import RepositoryRecordNotFoundError
from app.standards.repository import FileStandardRepository

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "standards"


def test_file_repository_loads_records() -> None:
    repository = FileStandardRepository(FIXTURES_DIR)

    standard = repository.load_standard("ITSAR")
    version = repository.load_version("ITSAR", "2.0.0")
    node = repository.load_node("ITSAR", "2.0.0", "node-1")
    requirements = repository.load_requirements("ITSAR", "2.0.0", node_id="node-1")
    requirement = repository.load_requirement("ITSAR", "2.0.0", "req-1")

    assert standard.code == "ITSAR"
    assert version.version == "2.0.0"
    assert node.identifier == "2.1"
    assert len(requirements) == 1
    assert requirement.clause_id == "2.1.1"


def test_file_repository_raises_for_missing_records() -> None:
    repository = FileStandardRepository(FIXTURES_DIR)

    with pytest.raises(RepositoryRecordNotFoundError):
        repository.load_standard("IEC62443")

    with pytest.raises(RepositoryRecordNotFoundError):
        repository.load_version("ITSAR", "9.9.9")

    with pytest.raises(RepositoryRecordNotFoundError):
        repository.load_node("ITSAR", "2.0.0", "missing-node")

    with pytest.raises(RepositoryRecordNotFoundError):
        repository.load_requirement("ITSAR", "2.0.0", "missing-requirement")


def test_file_repository_resolves_nested_standard_directories() -> None:
    nested_repository = FileStandardRepository(FIXTURES_DIR.parent.parent)

    standard = nested_repository.load_standard("ITSAR")

    assert standard.code == "ITSAR"
