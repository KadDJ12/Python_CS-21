import os
from abc import ABC, abstractmethod
from copy import copy
from pathlib import Path

from models import TrialCard
from serializers import Serializer


class TrialNotFoundError(Exception):
    pass


class TrialAlreadyExistsError(Exception):
    pass


class TrialRepository(ABC):
    """Єдина точка доступу до карток досліджень."""

    @abstractmethod
    def add(self, card: TrialCard) -> None:
        pass

    @abstractmethod
    def get(self, trial_id: str) -> TrialCard:
        pass

    @abstractmethod
    def list_all(self) -> list[TrialCard]:
        pass

    @abstractmethod
    def update(self, card: TrialCard) -> None:
        pass

    @abstractmethod
    def delete(self, trial_id: str) -> None:
        pass


class InMemoryTrialRepository(TrialRepository):
    def __init__(self):
        self._cards: dict[str, TrialCard] = {}

    def add(self, card: TrialCard) -> None:
        if card.trial_id in self._cards:
            raise TrialAlreadyExistsError(card.trial_id)
        self._cards[card.trial_id] = copy(card)

    def get(self, trial_id: str) -> TrialCard:
        if trial_id not in self._cards:
            raise TrialNotFoundError(trial_id)
        return copy(self._cards[trial_id])

    def list_all(self) -> list[TrialCard]:
        return [copy(card) for card in self._cards.values()]

    def update(self, card: TrialCard) -> None:
        if card.trial_id not in self._cards:
            raise TrialNotFoundError(card.trial_id)
        self._cards[card.trial_id] = copy(card)

    def delete(self, trial_id: str) -> None:
        if trial_id not in self._cards:
            raise TrialNotFoundError(trial_id)
        del self._cards[trial_id]


class FileTrialRepository(TrialRepository):
    """Зберігає картки у файлі. Формат визначає переданий серіалізатор."""

    def __init__(self, path, serializer: Serializer):
        self._path = Path(path)
        self._serializer = serializer
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def add(self, card: TrialCard) -> None:
        cards = self._load()
        if card.trial_id in cards:
            raise TrialAlreadyExistsError(card.trial_id)
        cards[card.trial_id] = card
        self._save(cards)

    def get(self, trial_id: str) -> TrialCard:
        cards = self._load()
        if trial_id not in cards:
            raise TrialNotFoundError(trial_id)
        return cards[trial_id]

    def list_all(self) -> list[TrialCard]:
        return list(self._load().values())

    def update(self, card: TrialCard) -> None:
        cards = self._load()
        if card.trial_id not in cards:
            raise TrialNotFoundError(card.trial_id)
        cards[card.trial_id] = card
        self._save(cards)

    def delete(self, trial_id: str) -> None:
        cards = self._load()
        if trial_id not in cards:
            raise TrialNotFoundError(trial_id)
        del cards[trial_id]
        self._save(cards)

    def _load(self) -> dict[str, TrialCard]:
        if not self._path.exists():
            return {}
        text = self._path.read_text(encoding="utf-8")
        cards = self._serializer.loads(text)
        return {card.trial_id: card for card in cards}

    def _save(self, cards: dict[str, TrialCard]) -> None:
        text = self._serializer.dumps(list(cards.values()))
        tmp_path = self._path.with_name(self._path.name + ".tmp")
        try:
            with open(tmp_path, "w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            os.replace(tmp_path, self._path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink()
            raise
