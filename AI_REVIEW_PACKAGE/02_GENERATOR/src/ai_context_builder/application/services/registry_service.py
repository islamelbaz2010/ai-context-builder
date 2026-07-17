"""Registry CRUD service (EXE-010).

Thin wrapper over ``CoreRecordStore`` for ``REG-*`` records.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ...domain.eunoia_entities import RecordStatus, RegistryEntity, RegistryEntityType
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, ValidationGate, ValidationResult


class RegistryService:
    """Create and retrieve EPOS registry entities."""

    def __init__(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        self._store = store
        self._allocator = allocator
        self._gate = ValidationGate()

    def propose(
        self,
        entity_type: RegistryEntityType,
        short_name: str,
        name: str,
        trust_domain: str = "public",
        metadata: dict[str, Any] | None = None,
        body: str = "",
    ) -> tuple[RegistryEntity, Path, ValidationResult]:
        """Create a PROPOSED registry entity and write it to the store."""
        record_id = self._allocator.allocate_reg(entity_type.name, short_name)
        fm: dict[str, Any] = {
            "id": record_id,
            "status": RecordStatus.PROPOSED.value,
            "name": name,
            "entity_type": entity_type.value,
            "trust_domain": trust_domain,
        }
        if metadata:
            fm["metadata"] = metadata

        result = self._gate.validate(record_id, fm)
        if not result.valid:
            raise ValueError(f"Invalid registry proposal {record_id}: {result.errors}")
        path = self._store.write_proposal("registry", record_id, fm, body)
        entity = RegistryEntity(
            id=record_id,
            name=name,
            entity_type=entity_type,
            trust_domain=trust_domain,
            metadata=metadata or {},
        )
        return entity, path, result

    def propose_relationship(
        self,
        source_registry_id: str,
        target_registry_id: str,
        relationship_type: str,
        name: str = "",
        trust_domain: str = "public",
        metadata: dict[str, Any] | None = None,
        body: str = "",
    ) -> tuple[RegistryEntity, Path, ValidationResult]:
        """Create a PROPOSED REL-* relationship record between two registry entities."""
        record_id = self._allocator.allocate_rel()
        fm: dict[str, Any] = {
            "id": record_id,
            "status": RecordStatus.PROPOSED.value,
            "name": name or f"{relationship_type}: {source_registry_id} -> {target_registry_id}",
            "entity_type": RegistryEntityType.RELATIONSHIP.value,
            "trust_domain": trust_domain,
            "source_registry_id": source_registry_id,
            "target_registry_id": target_registry_id,
            "relationship_type": relationship_type,
        }
        if metadata:
            fm["metadata"] = metadata

        result = self._gate.validate(record_id, fm)
        if not result.valid:
            raise ValueError(f"Invalid relationship proposal {record_id}: {result.errors}")
        path = self._store.write_proposal("registry", record_id, fm, body)
        entity = RegistryEntity(
            id=record_id,
            name=fm["name"],
            entity_type=RegistryEntityType.RELATIONSHIP,
            trust_domain=trust_domain,
            metadata=metadata or {},
        )
        return entity, path, result

    def get(self, record_id: str) -> tuple[dict[str, Any], str] | None:
        """Return ``(frontmatter, body)`` for a registry record, or ``None``."""
        path = self._store.find_by_id(record_id)
        if path is None:
            return None
        return self._store.read(path)

    def list_all(self) -> list[Path]:
        return self._store.list_proposals("registry")
