import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from pydantic import ValidationError

from ticket_copilot.models import TicketAnalysis, TicketInput
from ticket_copilot.service import TicketService
from ticket_copilot.storage import TicketStore


def analysis() -> TicketAnalysis:
    return TicketAnalysis(
        summary="无法登录账户",
        category="账户访问",
        priority="普通",
        team="账户团队",
        reply_draft="您好，我们会协助您恢复访问。",
    )


class FakeAgent:
    async def run(self, user_input: str):
        if "FAIL" in user_input:
            raise RuntimeError("fake failure")
        return SimpleNamespace(output=analysis())


class ModelAndServiceTests(unittest.IsolatedAsyncioTestCase):
    def test_fixed_category_is_validated(self):
        data = analysis().model_dump()
        data["category"] = "随意分类"
        with self.assertRaises(ValidationError):
            TicketAnalysis(**data)

    async def test_service_accepts_structured_agent_output(self):
        result = await TicketService(agent=FakeAgent()).analyze(
            TicketInput(ticket_id="T-1", subject="", content="我无法登录")
        )
        self.assertEqual(result.team, "账户团队")

    async def test_csv_requires_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text("ticket_id,content\nT-1,hello\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "必须包含"):
                await TicketService(agent=FakeAgent()).analyze_csv(
                    source, Path(directory) / "output.csv"
                )

    async def test_csv_keeps_processing_after_row_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            destination = Path(directory) / "output.csv"
            with source.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=["ticket_id", "subject", "content"])
                writer.writeheader()
                writer.writerows([
                    {"ticket_id": "T-1", "subject": "ok", "content": "hello"},
                    {"ticket_id": "T-2", "subject": "bad", "content": "FAIL"},
                ])
            counts = await TicketService(agent=FakeAgent()).analyze_csv(source, destination)
            self.assertEqual(counts, (1, 1))
            self.assertIn("fake failure", destination.read_text(encoding="utf-8-sig"))


class StorageTests(unittest.TestCase):
    def test_save_and_list_duplicate_ticket_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            store = TicketStore(Path(directory) / "tickets.db")
            ticket = TicketInput(ticket_id="T-1", subject="登录", content="无法登录")
            first = store.save(ticket, analysis())
            second = store.save(ticket, analysis())
            rows = store.history()
            self.assertEqual([row["id"] for row in rows], [second, first])
            self.assertEqual(rows[0]["ticket_id"], "T-1")


if __name__ == "__main__":
    unittest.main()
