import requests
import telebot
import time
import threading
import os
import json

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)

ADDRESS_DATA = {
    "city": "Буча",
    "street": "Назарія Яремчука",
    "house": "17-г"
}

STATUS_FILE = "status.json"
CHECK_INTERVAL = 300

subscribers = set()


def load_last_status():
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, "r") as f:
            return json.load(f)
    return {"status": None}


def save_last_status(status):
    with open(STATUS_FILE, "w") as f:
        json.dump({"status": status}, f)


def check_power():
    url = "https://api.dtek-krem.com.ua/api/outages/by-address"
    try:
        response = requests.post(url, json=ADDRESS_DATA, timeout=15)
        data = response.json()

        if data.get("hasOutage") is True:
            return "🔴 Світла немає"
        else:
            return "🟢 Світло є"

    except:
        return None


@bot.message_handler(commands=["start"])
def add_user(message):
    subscribers.add(message.chat.id)
    bot.send_message(message.chat.id, "Бот підключено ✅")


def monitor():
    state = load_last_status()
    last_status = state["status"]

    while True:
        status = check_power()

        if status and status != last_status:
            save_last_status(status)

            for chat_id in subscribers:
                bot.send_message(chat_id, f"⚡ Зміна статусу:\n{status}")

            last_status = status

        time.sleep(CHECK_INTERVAL)


threading.Thread(target=monitor, daemon=True).start()

bot.infinity_polling(timeout=60, long_polling_timeout=60)
