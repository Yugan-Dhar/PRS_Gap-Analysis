"""Standard repository access layer."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.core.exceptions import RepositoryRecordNotFoundError
from app.schemas import Requirement, Standard, StandardNode, StandardVersion


class StandardRepository(ABC):
    """Abstract contract for loading normalized standard data."""

    @abstractmethod
    def load_standard(self, standard_code: str) -> Standard:
        """Load standard metadata."""

    @abstractmethod
    def load_version(self, standard_code: str, version: str) -> StandardVersion:
        """Load a specific standard version."""

    @abstractmethod
    def load_requirement(
        self,
        standard_code: str,
        version: str,
        requirement_id: str,
    ) -> Requirement:
        """Load a single requirement."""

    @abstractmethod
    def load_requirements(
        self,
        standard_code: str,
        version: str,
        *,
        node_id: str | None = None,
    ) -> list[Requirement]:
        """Load requirements for a standard version, optionally filtered by node."""

    @abstractmethod
    def load_node(self, standard_code: str, version: str, node_id: str) -> StandardNode:
        """Load a hierarchy node."""


class FileStandardRepository(StandardRepository):
    """File-based repository for normalized standard artifacts."""

    def __init__(self, standards_dir: Path) -> None:
        self.standards_dir = standards_dir

    def load_standard(self, standard_code: str) -> Standard:
        payload = self._load_standard_payload(standard_code)
        return Standard.model_validate(payload["standard"])

    def load_version(self, standard_code: str, version: str) -> StandardVersion:
        payload = self._load_standard_payload(standard_code)
        versions = payload.get("versions", [])
        for item in versions:
            candidate = StandardVersion.model_validate(item)
            if candidate.version == version:
                return candidate
        raise RepositoryRecordNotFoundError(
            f"Version '{version}' was not found for standard '{standard_code}'."
        )

    def load_requirement(
        self,
        standard_code: str,
        version: str,
        requirement_id: str,
    ) -> Requirement:
        requirements = self.load_requirements(standard_code, version)
        for requirement in requirements:
            if requirement.id == requirement_id:
                return requirement
        raise RepositoryRecordNotFoundError(
            f"Requirement '{requirement_id}' was not found for standard "
            f"'{standard_code}' version '{version}'."
        )

    def load_requirements(
        self,
        standard_code: str,
        version: str,
        *,
        node_id: str | None = None,
    ) -> list[Requirement]:
        self.load_version(standard_code, version)
        payload = self._load_json(self._standard_dir(standard_code) / "requirements.json")
        requirements = [
            Requirement.model_validate(item)
            for item in payload
            if item["standard_version"] == version
        ]
        if node_id is not None:
            requirements = [item for item in requirements if item.node_id == node_id]
        return requirements

    def load_node(self, standard_code: str, version: str, node_id: str) -> StandardNode:
        self.load_version(standard_code, version)
        payload = self._load_json(self._standard_dir(standard_code) / "nodes.json")
        for item in payload:
            node = StandardNode.model_validate(item)
            if node.standard_version == version and node.id == node_id:
                return node
        raise RepositoryRecordNotFoundError(
            f"Node '{node_id}' was not found for standard '{standard_code}' version "
            f"'{version}'."
        )

    def _standard_dir(self, standard_code: str) -> Path:
        direct = self.standards_dir / standard_code.lower()
        if (direct / "standard.json").exists():
            return direct

        for candidate in self.standards_dir.rglob(standard_code.lower()):
            if candidate.is_dir() and (candidate / "standard.json").exists():
                return candidate

        return direct

    def _load_standard_payload(self, standard_code: str) -> dict[str, object]:
        return self._load_json(self._standard_dir(standard_code) / "standard.json")

    @staticmethod
    def _load_json(path: Path) -> object:
        if not path.exists():
            raise RepositoryRecordNotFoundError(f"Repository file '{path}' was not found.")
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)


def get_standard_repository(
    settings: Settings = Depends(get_settings),
) -> StandardRepository:
    """FastAPI dependency for repository access."""

    return FileStandardRepository(settings.standards_dir)
