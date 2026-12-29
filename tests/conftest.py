import pytest


@pytest.fixture(autouse=True)
def database(tmp_path, monkeypatch):
    """Every test gets its own, not yet existing, database file, so none touches real data."""
    path = tmp_path / "packing-list.db"
    monkeypatch.setenv("PACKING_LIST_DB", str(path))
    return path
