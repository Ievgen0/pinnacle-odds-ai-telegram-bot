
# AI Sports Odds & +EV Telegram Scanner Bot

An automated, zero-dependency Python Telegram bot that scans sharp bookmaker lines (**Pinnacle**), strips bookmaker margin to calculate **dynamic Elo win probabilities**, detects **positive Expected Value (+EV)** opportunities, and performs real-time **AI risk & injury audits** via **Groq LLM API (Llama 3.3 70B)**.

---

## Live Telegram Output

![Live Telegram Demo](Screenshot_20261203-155035.jpg)

---

## Core Architecture & Features

- **Zero-Dependency Python Core:** Built exclusively on Python's built-in `urllib`, `json`, and `math` libraries — zero external dependency conflicts, minimal RAM footprint (~15 MB), and instant deployment on any Linux VPS or cloud container.
- **No-Vig Fair Probability & Dynamic Elo:** Converts Pinnacle decimal odds into margin-free probabilities and computes dynamic Elo ratings with home-advantage adjustments.
- **AI Risk & Injury Veto Engine:** Integrates **Groq API (`llama-3.3-70b-versatile`)** with strict JSON schema output to automatically filter out matches with key injuries, fatigue, or lineup issues before generating alerts.
- **Real-Time Telegram Interface:** Clean `/start` and `/scan` commands delivering structured, actionable metrics directly to Telegram.

---

## Quick Start & Deployment

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd pinnacle-odds-ai-telegram-bot
   ```

2. **Set your environment variables:**
   ```bash
   export TELEGRAM_BOT_TOKEN="your_telegram_bot_token"
   export ODDS_API_KEY="your_the_odds_api_key"
   export GROQ_API_KEY="your_groq_api_key"
   ```

3. **Run the bot:**
   ```bash
   python3 main.py
   ```

---

## Custom Development & Inquiries

Need a custom odds parser, dropping-odds alert system, multi-bookmaker arbitrage scanner, or AI-powered Telegram bot tailored to your specific sports and risk rules? Feel free to reach out via **Upwork** or open an issue in this repository.
