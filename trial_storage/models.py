from dataclasses import asdict, dataclass

ALLOWED_STATUSES = ("active", "suspended", "completed")
ALLOWED_PHASES = (1, 2, 3, 4)


@dataclass
class TrialCard:
    """Картка клінічного дослідження."""

    trial_id: str
    title: str
    drug_name: str
    phase: int
    participants: int
    status: str = "active"

    def __post_init__(self):
        if not self.trial_id:
            raise ValueError("trial_id не може бути порожнім")
        if self.phase not in ALLOWED_PHASES:
            raise ValueError(f"Невірна фаза дослідження: {self.phase}")
        if self.participants < 0:
            raise ValueError("Кількість учасників не може бути від'ємною")
        if self.status not in ALLOWED_STATUSES:
            raise ValueError(f"Невідомий статус: {self.status}")

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "TrialCard":
        return cls(
            trial_id=str(data["trial_id"]),
            title=str(data["title"]),
            drug_name=str(data["drug_name"]),
            phase=int(data["phase"]),
            participants=int(data["participants"]),
            status=str(data["status"]),
        )
