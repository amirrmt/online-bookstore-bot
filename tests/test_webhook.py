import importlib.util
import os
import unittest
from unittest.mock import Mock, patch

HAS_DEPS = all(importlib.util.find_spec(m) for m in ("flask", "telebot", "dotenv"))


@unittest.skipUnless(HAS_DEPS, "Flask, dotenv and pyTelegramBotAPI are not installed")
class WebhookTests(unittest.TestCase):
    def setUp(self):
        from app import create_app
        self.factory = Mock()
        self.client = create_app(self.factory).test_client()
        self.env = patch.dict(os.environ, {"BOT_TOKEN": "123:fake", "WEBHOOK_SECRET": "test-secret"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_health(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_secret_required(self):
        self.assertEqual(self.client.post("/webhook", json={"update_id": 1}).status_code, 403)
        self.factory.assert_not_called()

    def test_invalid_payload(self):
        self.assertEqual(self.client.post("/webhook", json={}, headers={
            "X-Telegram-Bot-Api-Secret-Token": "test-secret"}).status_code, 400)
        self.factory.assert_not_called()

    def test_valid_update(self):
        response = self.client.post("/webhook", json={"update_id": 1, "message": {
            "message_id": 1, "date": 1, "chat": {"id": 123, "type": "private"},
            "from": {"id": 123, "is_bot": False, "first_name": "Test"}, "text": "/start"
        }}, headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"})
        self.assertEqual(response.status_code, 200)
        self.factory.assert_called_once_with("123:fake")
        self.factory.return_value.process_new_updates.assert_called_once()


if __name__ == "__main__":
    unittest.main()
