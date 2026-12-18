import tempfile
import unittest
from pathlib import Path
from unittest import mock

from models import TrialCard
from repository import (
    FileTrialRepository,
    InMemoryTrialRepository,
    TrialAlreadyExistsError,
    TrialNotFoundError,
)
from serializers import CsvSerializer, JsonSerializer
from service import TrialService


def make_card(trial_id="FI-001", status="active", participants=100):
    return TrialCard(
        trial_id=trial_id,
        title="Тестове дослідження",
        drug_name="Farmacin",
        phase=2,
        participants=participants,
        status=status,
    )


class InMemoryRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryTrialRepository()

    def test_add_and_get(self):
        card = make_card()
        self.repo.add(card)
        self.assertEqual(self.repo.get("FI-001"), card)

    def test_add_duplicate_raises(self):
        self.repo.add(make_card())
        with self.assertRaises(TrialAlreadyExistsError):
            self.repo.add(make_card())

    def test_get_missing_raises(self):
        with self.assertRaises(TrialNotFoundError):
            self.repo.get("UNKNOWN")

    def test_list_all(self):
        self.repo.add(make_card("FI-001"))
        self.repo.add(make_card("FI-002"))
        ids = [card.trial_id for card in self.repo.list_all()]
        self.assertEqual(ids, ["FI-001", "FI-002"])

    def test_update(self):
        self.repo.add(make_card())
        self.repo.update(make_card(status="completed"))
        self.assertEqual(self.repo.get("FI-001").status, "completed")

    def test_update_missing_raises(self):
        with self.assertRaises(TrialNotFoundError):
            self.repo.update(make_card())

    def test_delete(self):
        self.repo.add(make_card())
        self.repo.delete("FI-001")
        self.assertEqual(self.repo.list_all(), [])

    def test_delete_missing_raises(self):
        with self.assertRaises(TrialNotFoundError):
            self.repo.delete("FI-001")

    def test_changing_returned_card_does_not_change_storage(self):
        self.repo.add(make_card(participants=100))
        card = self.repo.get("FI-001")
        card.participants = 999
        self.assertEqual(self.repo.get("FI-001").participants, 100)


class TrialServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = TrialService(InMemoryTrialRepository())
        self.service.register(make_card("FI-001", participants=100))
        self.service.register(make_card("FI-002"))

    def test_enroll_adds_participants(self):
        card = self.service.enroll("FI-001", 20)
        self.assertEqual(card.participants, 120)

    def test_enroll_into_completed_trial_raises(self):
        self.service.complete("FI-001")
        with self.assertRaises(ValueError):
            self.service.enroll("FI-001", 5)

    def test_active_trials(self):
        self.service.complete("FI-002")
        ids = [card.trial_id for card in self.service.active_trials()]
        self.assertEqual(ids, ["FI-001"])


class ModelTests(unittest.TestCase):
    def test_invalid_phase_raises(self):
        with self.assertRaises(ValueError):
            TrialCard("FI-001", "Назва", "Препарат", 7, 10)

    def test_dict_round_trip(self):
        card = make_card()
        self.assertEqual(TrialCard.from_dict(card.to_dict()), card)


class FileRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def check_round_trip(self, serializer, file_name):
        path = Path(self.folder.name) / file_name
        repo = FileTrialRepository(path, serializer)
        repo.add(make_card("FI-001"))
        repo.add(make_card("FI-002"))

        reopened = FileTrialRepository(path, serializer)
        self.assertEqual(reopened.get("FI-002"), make_card("FI-002"))
        self.assertEqual(len(reopened.list_all()), 2)
        self.assertFalse(path.with_name(file_name + ".tmp").exists())

    def test_json_storage(self):
        self.check_round_trip(JsonSerializer(), "trials.json")

    def test_csv_storage(self):
        self.check_round_trip(CsvSerializer(), "trials.csv")

    def test_failed_write_keeps_old_file(self):
        path = Path(self.folder.name) / "trials.json"
        repo = FileTrialRepository(path, JsonSerializer())
        repo.add(make_card("FI-001"))
        old_content = path.read_text(encoding="utf-8")

        with mock.patch("repository.os.replace", side_effect=OSError("збій")):
            with self.assertRaises(OSError):
                repo.add(make_card("FI-002"))

        self.assertEqual(path.read_text(encoding="utf-8"), old_content)
        self.assertFalse(path.with_name("trials.json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
