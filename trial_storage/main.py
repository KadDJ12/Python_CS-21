from models import TrialCard
from repository import FileTrialRepository, TrialAlreadyExistsError
from serializers import CsvSerializer, JsonSerializer
from service import TrialService


def build_service(storage_format: str) -> TrialService:
    if storage_format == "csv":
        repository = FileTrialRepository("data/trials.csv", CsvSerializer())
    else:
        repository = FileTrialRepository("data/trials.json", JsonSerializer())
    return TrialService(repository)


def main():
    service = build_service("json")

    new_cards = [
        TrialCard("FI-834", "Стабільність препарату при -20°C", "Cryofarm", 3, 240),
        TrialCard("FI-835", "Безпека нової дози", "Cardiolex", 2, 80),
    ]
    for card in new_cards:
        try:
            service.register(card)
        except TrialAlreadyExistsError:
            print(f"{card.trial_id} вже є у сховищі")

    service.enroll("FI-835", 15)
    service.complete("FI-834")

    print("Активні дослідження:")
    for card in service.active_trials():
        print(f"  {card.trial_id}: {card.title} ({card.participants} учасників)")


if __name__ == "__main__":
    main()
