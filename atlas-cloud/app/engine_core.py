"""Small, dependency-light execution kernel for Atlas domain engines.

The kernel deliberately does not load the citizen population into memory. Callers
provide an iterable and receive bounded result batches that can be persisted
before the next batch is processed.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Callable, Generic, Iterable, Iterator, TypeVar

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


@dataclass(frozen=True, slots=True)
class EngineManifest:
    engine_id: str
    version: str
    api_version: str
    schema_version: int
    status: str = "planned"


@dataclass(frozen=True, slots=True)
class BatchResult(Generic[OutputT]):
    batch_number: int
    processed: int
    items: tuple[OutputT, ...]


class EngineRegistry:
    """In-memory metadata registry; domain engines register explicit manifests."""

    def __init__(self) -> None:
        self._engines: dict[str, EngineManifest] = {}

    def register(self, manifest: EngineManifest) -> None:
        if manifest.engine_id in self._engines:
            raise ValueError(f"engine already registered: {manifest.engine_id}")
        if manifest.schema_version < 1:
            raise ValueError("schema_version must be >= 1")
        self._engines[manifest.engine_id] = manifest

    def list(self) -> list[dict[str, object]]:
        return [asdict(item) for item in sorted(
            self._engines.values(), key=lambda value: value.engine_id
        )]

    def get(self, engine_id: str) -> EngineManifest | None:
        return self._engines.get(engine_id)


def iter_batches(
    records: Iterable[InputT],
    transform: Callable[[InputT], OutputT],
    *,
    batch_size: int = 250,
    max_records: int | None = None,
) -> Iterator[BatchResult[OutputT]]:
    """Transform a stream in bounded chunks without materializing all input.

    max_records is an explicit safety ceiling for untrusted or large jobs.
    """
    if not 1 <= batch_size <= 1000:
        raise ValueError("batch_size must be between 1 and 1000")
    if max_records is not None and max_records < 1:
        raise ValueError("max_records must be >= 1")

    batch: list[OutputT] = []
    processed = 0
    batch_number = 0

    for record in records:
        if max_records is not None and processed >= max_records:
            raise ValueError("simulation exceeded max_records safety limit")
        batch.append(transform(record))
        processed += 1
        if len(batch) == batch_size:
            batch_number += 1
            yield BatchResult(batch_number, processed, tuple(batch))
            batch.clear()

    if batch:
        batch_number += 1
        yield BatchResult(batch_number, processed, tuple(batch))
