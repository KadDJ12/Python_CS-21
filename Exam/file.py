import csv
import json
import os
from dataclasses import dataclass, asdict


@dataclass
class TrialCard:
    trial_id: str
    drug: str
    phase: int
    status: str
    patients: int


class JsonSerializer:
    def save(self, path, cards):
        data = [asdict(card) for card in cards]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [TrialCard(**item) for item in data]


class CsvSerializer:
    fields = ["trial_id", "drug", "phase", "status", "patients"]

    def save(self, path, cards):
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.fields)
            writer.writeheader()
            for card in cards:
                writer.writerow(asdict(card))

    def load(self, path):
        cards = []
        with open(path, "r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                card = TrialCard(
                    trial_id=row["trial_id"],
                    drug=row["drug"],
                    phase=int(row["phase"]),
                    status=row["status"],
                    patients=int(row["patients"]),
                )
                cards.append(card)
        return cards


class TrialRepository:
    def add(self, card):
        raise NotImplementedError

    def get(self, trial_id):
        raise NotImplementedError

    def list_all(self):
        raise NotImplementedError

    def delete(self, trial_id):
        raise NotImplementedError


class InMemoryTrialRepository(TrialRepository):
    def __init__(self):
        self.cards = {}

    def add(self, card):
        if card.trial_id in self.cards:
            raise ValueError(f"Картка {card.trial_id} вже існує")
        self.cards[card.trial_id] = card

    def get(self, trial_id):
        return self.cards.get(trial_id)

    def list_all(self):
        return list(self.cards.values())

    def delete(self, trial_id):
        if trial_id not in self.cards:
            raise KeyError(f"Картки {trial_id} не існує")
        del self.cards[trial_id]


class FileTrialRepository(InMemoryTrialRepository):
    def __init__(self, path, serializer):
        super().__init__()
        self.path = path
        self.serializer = serializer
        if os.path.exists(path):
            for card in serializer.load(path):
                self.cards[card.trial_id] = card

    def add(self, card):
        super().add(card)
        self._save()

    def delete(self, trial_id):
        super().delete(trial_id)
        self._save()

    def _save(self):
        tmp_path = self.path + ".tmp"
        self.serializer.save(tmp_path, self.list_all())
        os.replace(tmp_path, self.path)