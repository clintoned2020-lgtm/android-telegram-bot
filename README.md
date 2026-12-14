# Android Telegram Automation Bot

A lightweight Python Telegram bot running inside Termux (`proot-distro` Ubuntu) that turns Telegram into a secure remote control hub for Android automation scripts and hardware stats.

## Features
- **`/weather`** — Fetches live local weather conditions via Open-Meteo and triggers an Android notification.
- **`/news`** — Scrapes the top 10 live tech headlines from Hacker News.
- **`/clean`** — Organizes files in the Android `Downloads` folder by category.
- **`/battery`** — Queries `termux-battery-status` to report battery percentage, charging state, health, and temperature.
- **User ID Lock** — Restricts access exclusively to a single authorized Telegram User ID.

## Setup Instructions

1. **Install dependencies:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   Create a `.env` file in the project root with your Telegram Bot Token (from `@BotFather`) and your numeric Telegram User ID:
   ```env
   BOT_TOKEN=your_telegram_bot_token_here
   ALLOWED_USER_ID=123456789
   ```

3. **Run the bot:**
   ```bash
   python3 bot.py
   ```
