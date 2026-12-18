import pytest

from trial_storage import (
    TrialCard,
    InMemoryTrialRepository,
    FileTrialRepository,
    JsonSerializer,
    CsvSerializer,
)


def make_card(trial_id="T-1"):
    return TrialCard(trial_id=trial_id, drug="Aspirin", phase=2, status="active", patients=40)


def test_add_and_get():
    repo = InMemoryTrialRepository()
    card = make_card()
    repo.add(card)
    assert repo.get("T-1") == card


def test_get_missing_returns_none():
    repo = InMemoryTrialRepository()
    assert repo.get("NOPE") is None


def test_list_all():
    repo = InMemoryTrialRepository()
    repo.add(make_card("T-1"))
    repo.add(make_card("T-2"))
    assert len(repo.list_all()) == 2


def test_add_duplicate_raises():
    repo = InMemoryTrialRepository()
    repo.add(make_card())
    with pytest.raises(ValueError):
        repo.add(make_card())


def test_delete():
    repo = InMemoryTrialRepository()
    repo.add(make_card())
    repo.delete("T-1")
    assert repo.get("T-1") is None


def test_delete_missing_raises():
    repo = InMemoryTrialRepository()
    with pytest.raises(KeyError):
        repo.delete("NOPE")


def test_file_repository_keeps_data(tmp_path):
    for serializer, name in [(JsonSerializer(), "cards.json"), (CsvSerializer(), "cards.csv")]:
        path = str(tmp_path / name)
        repo = FileTrialRepository(path, serializer)
        repo.add(make_card())

        reopened = FileTrialRepository(path, serializer)
        assert reopened.get("T-1") == make_card()