import json
import os
import shlex
import subprocess
import time
import requests

def load_env(filepath):
  with open(filepath) as f:
    for line in f:
      if "=" in line and not line.startswith("#"):
        key, val = line.strip().split("=", 1)
        os.environ[key] = val

load_env(os.path.join(os.path.dirname(__file__), ".env"))

TOKEN = os.environ["BOT_TOKEN"]
ALLOWED_USER_ID = int(os.environ["ALLOWED_USER_ID"])

API_HOST = "api." + "telegram.org"
BASE_URL = f"https://{API_HOST}/bot{TOKEN}"
TERMUX_BATTERY = "/data/data/com.termux/files/usr/bin/termux-battery-status"

WEATHER_CMD = (
    "/home/Corebase/projects/weather/venv/bin/python3"
    " /home/Corebase/projects/weather/weather.py"
)
TRACKER_CMD = "python3 /home/Corebase/projects/tracker/tracker.py"
TASKS_CMD = "python3 /home/Corebase/projects/tasks/tasks.py"

SCRIPTS = {
    "/news": (
        "/home/Corebase/projects/scraper/venv/bin/python3"
        " /home/Corebase/projects/scraper/news.py"
    ),
    "/clean": "python3 /home/Corebase/projects/organizer/organize.py",
}

def send_message(chat_id, text):
  requests.post(
      f"{BASE_URL}/sendMessage", json={"chat_id": chat_id, "text": text}
  )

def get_battery_status():
  result = subprocess.run(
      ["env", "PREFIX=/data/data/com.termux/files/usr", TERMUX_BATTERY],
      capture_output=True,
      text=True,
  )
  data = json.loads(result.stdout)
  temp_f = round((data["temperature"] * 9 / 5) + 32, 1)
  return (
      f"Battery: {data['percentage']}%\n"
      f"Status: {data['status']} ({data['plugged']})\n"
      f"Health: {data['health']} | Temp: {temp_f}°F"
  )

def run_bot():
  offset = None
  print(f"Python Telegram bot listening (Locked to ID: {ALLOWED_USER_ID})...")

  while True:
    try:
      params = {"timeout": 30, "offset": offset}
      res = requests.get(
          f"{BASE_URL}/getUpdates", params=params, timeout=35
      ).json()

      for update in res.get("result", []):
        offset = update["update_id"] + 1
        msg = update.get("message", {})
        text = msg.get("text", "").strip()
        chat_id = msg.get("chat", {}).get("id")
        user_id = msg.get("from", {}).get("id")

        if not chat_id or not text:
          continue

        if user_id != ALLOWED_USER_ID:
          send_message(chat_id, "Unauthorized user.")
          continue

        if text in ("/start", "/help"):
          send_message(
              chat_id,
              "Android Bot Online!\n\n"
              "Commands:\n"
              "/weather [city] - Live forecast\n"
              "/news - Top 10 tech headlines\n"
              "/clean - Organize Downloads\n"
              "/battery - Phone battery status\n"
              "/spend [amt cat note] - Log or view expenses\n"
              "/delete <id> - Delete an expense entry\n"
              "/reset - Clear all expense entries\n"
              "/todo [task | done <id> | delete <id> | clear] - Manage tasks",
          )
        elif text == "/battery":
          send_message(chat_id, get_battery_status())
        elif text == "/weather" or text.startswith("/weather "):
          city = text[8:].strip()
          cmd = (
              f"{WEATHER_CMD} {shlex.quote(city)}" if city else WEATHER_CMD
          )
          label = f"weather for {city}" if city else "local weather"
          send_message(chat_id, f"Checking {label}...")
          result = subprocess.run(
              cmd, shell=True, capture_output=True, text=True
          )
          output = result.stdout or result.stderr or "Done!"
          send_message(chat_id, output[:4000])
        elif text == "/spend" or text.startswith("/spend "):
          args_str = text[6:].strip()
          if args_str:
            safe_args = " ".join(shlex.quote(a) for a in args_str.split())
            cmd = f"{TRACKER_CMD} add {safe_args}"
          else:
            cmd = TRACKER_CMD
          result = subprocess.run(
              cmd, shell=True, capture_output=True, text=True
          )
          output = result.stdout or result.stderr or "Done!"
          send_message(chat_id, output[:4000])
        elif text.startswith("/delete "):
          entry_id = text[8:].strip()
          if not entry_id.isdigit():
            send_message(chat_id, "Usage: /delete <id> (e.g., /delete 2)")
          else:
            result = subprocess.run(
                f"{TRACKER_CMD} delete {entry_id}",
                shell=True,
                capture_output=True,
                text=True,
            )
            send_message(chat_id, result.stdout or result.stderr or "Done!")
        elif text == "/reset":
          result = subprocess.run(
              f"{TRACKER_CMD} reset",
              shell=True,
              capture_output=True,
              text=True,
          )
          send_message(chat_id, result.stdout or result.stderr or "Done!")
        elif text == "/todo" or text.startswith("/todo "):
          args_str = text[5:].strip()
          parts = args_str.split()
          if not parts:
            cmd = TASKS_CMD
          elif parts[0].lower() in ("done", "delete") and len(parts) >= 2 and parts[1].isdigit():
            cmd = f"{TASKS_CMD} {parts[0].lower()} {parts[1]}"
          elif parts[0].lower() == "clear":
            cmd = f"{TASKS_CMD} clear"
          else:
            cmd = f"{TASKS_CMD} add {shlex.quote(args_str)}"
          result = subprocess.run(
              cmd, shell=True, capture_output=True, text=True
          )
          output = result.stdout or result.stderr or "Done!"
          send_message(chat_id, output[:4000])
        elif text in SCRIPTS:
          send_message(chat_id, f"Running {text}...")
          result = subprocess.run(
              SCRIPTS[text], shell=True, capture_output=True, text=True
          )
          output = result.stdout or result.stderr or "Done!"
          send_message(chat_id, output[:4000])
    except Exception as e:
      print("Polling error:", e)
      time.sleep(3)

if __name__ == "__main__":
  run_bot()
