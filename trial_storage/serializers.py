import csv
import io
import json
from abc import ABC, abstractmethod
from dataclasses import fields

from models import TrialCard


class Serializer(ABC):
    """Перетворює список карток у текст і назад."""

    @abstractmethod
    def dumps(self, cards: list[TrialCard]) -> str:
        pass

    @abstractmethod
    def loads(self, text: str) -> list[TrialCard]:
        pass


class JsonSerializer(Serializer):
    def dumps(self, cards: list[TrialCard]) -> str:
        data = [card.to_dict() for card in cards]
        return json.dumps(data, ensure_ascii=False, indent=2)

    def loads(self, text: str) -> list[TrialCard]:
        if not text.strip():
            return []
        data = json.loads(text)
        return [TrialCard.from_dict(item) for item in data]


class CsvSerializer(Serializer):
    FIELD_NAMES = [field.name for field in fields(TrialCard)]

    def dumps(self, cards: list[TrialCard]) -> str:
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=self.FIELD_NAMES, lineterminator="\n")
        writer.writeheader()
        for card in cards:
            writer.writerow(card.to_dict())
        return buffer.getvalue()

    def loads(self, text: str) -> list[TrialCard]:
        if not text.strip():
            return []
        reader = csv.DictReader(io.StringIO(text))
        return [TrialCard.from_dict(row) for row in reader]
