import pytest

from app.engine_core import EngineManifest, EngineRegistry, iter_batches


def test_registry_rejects_duplicate_and_lists_stably():
    registry = EngineRegistry()
    registry.register(EngineManifest("economy", "0.1.0", "1", 1, "prototype"))
    registry.register(EngineManifest("citizens", "0.1.0", "1", 1, "prototype"))
    assert [row["engine_id"] for row in registry.list()] == ["citizens", "economy"]
    with pytest.raises(ValueError):
        registry.register(EngineManifest("economy", "0.2.0", "1", 1))


def test_iter_batches_is_bounded_and_counts_records():
    batches = list(iter_batches(range(7), lambda value: value * 2, batch_size=3))
    assert [batch.items for batch in batches] == [(0, 2, 4), (6, 8, 10), (12,)]
    assert [batch.processed for batch in batches] == [3, 6, 7]


def test_iter_batches_rejects_unsafe_limits():
    with pytest.raises(ValueError):
        list(iter_batches(range(1), lambda value: value, batch_size=1001))
    with pytest.raises(ValueError):
        list(iter_batches(range(3), lambda value: value, batch_size=2, max_records=2))
