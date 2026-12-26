"""Vercel-compatible Flask application; Telegram webhook is the only bot entrypoint."""
import hmac
import os
import json
from flask import Flask, request
from dotenv import load_dotenv
from bot import create_bot

load_dotenv()


def create_app(bot_factory=create_bot):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024

    @app.get("/")
    def health():
        return {"service": "Online Bookstore", "status": "ok"}

    @app.post("/webhook")
    def webhook():
        secret = os.environ.get("WEBHOOK_SECRET")
        supplied = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not secret or not hmac.compare_digest(secret.encode("utf-8"), supplied.encode("utf-8")):
            return {"error": "Forbidden"}, 403
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or type(payload.get("update_id")) is not int:
            return {"error": "Invalid update"}, 400
        token = os.environ.get("BOT_TOKEN")
        if not token:
            return {"error": "Service not configured"}, 503
        import telebot

        try:
            update = telebot.types.Update.de_json(json.dumps(payload))
            bot_factory(token).process_new_updates([update])
        except Exception:
            # No exception text: SDK exceptions may include sensitive URL/token details.
            return {"error": "Unable to process update"}, 503
        return {"ok": True}

    return app


app = create_app()
