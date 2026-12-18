from models import TrialCard
from repository import TrialRepository


class TrialService:
    """Бізнес-логіка. Про файли і формати нічого не знає."""

    def __init__(self, repository: TrialRepository):
        self._repository = repository

    def register(self, card: TrialCard) -> TrialCard:
        self._repository.add(card)
        return card

    def enroll(self, trial_id: str, count: int) -> TrialCard:
        if count <= 0:
            raise ValueError("Кількість нових учасників має бути більшою за 0")
        card = self._repository.get(trial_id)
        if card.status != "active":
            raise ValueError("Набір учасників можливий лише в активне дослідження")
        card.participants += count
        self._repository.update(card)
        return card

    def complete(self, trial_id: str) -> TrialCard:
        card = self._repository.get(trial_id)
        card.status = "completed"
        self._repository.update(card)
        return card

    def active_trials(self) -> list[TrialCard]:
        return [card for card in self._repository.list_all() if card.status == "active"]
