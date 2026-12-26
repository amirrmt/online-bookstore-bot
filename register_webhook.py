"""Run locally once after Vercel deployment. Reads secrets from .env."""
import os
import re
from dotenv import load_dotenv
import telebot
from bot import COMMANDS


def main():
    load_dotenv()
    token = os.environ["BOT_TOKEN"]
    secret = os.environ["WEBHOOK_SECRET"]
    url = os.environ["WEBHOOK_URL"].rstrip("/")
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+/webhook", url):
        raise SystemExit("WEBHOOK_URL must be the full HTTPS /webhook URL.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", secret):
        raise SystemExit("WEBHOOK_SECRET must be 1–256 letters, digits, underscores or hyphens.")
    try:
        bot = telebot.TeleBot(token, threaded=False)
        bot.set_my_commands([telebot.types.BotCommand(k, v) for k, v in COMMANDS])
        if not bot.set_webhook(url=url, secret_token=secret, allowed_updates=["message"]):
            raise RuntimeError("Webhook was not accepted")
        info = bot.get_webhook_info()
        if info.url != url:
            raise RuntimeError("Webhook URL was not confirmed")
        print("Webhook registered and verified.")
        print("Pending updates:", info.pending_update_count)
    except Exception:
        raise SystemExit("Telegram registration failed. Check connectivity, token and webhook URL.") from None


if __name__ == "__main__":
    main()
