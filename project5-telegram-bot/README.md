# 💬 Telegram Data Analytics Bot

A Telegram bot that gives you instant data insights on demand. Message it like a colleague — it replies with stats, charts, and AI-powered answers.

## 🚀 Features
- `/summary` — Full dataset overview
- `/sales` — Revenue by region, product, salesperson
- `/churn` — Customer churn breakdown
- `/top` — Top products, regions, quarters
- `/chart` — Sends a revenue chart image
- `/ask [question]` — Ask AI anything about the data
- Smart keyword detection (type "sales" without a command)

## 🛠️ Tech Stack
`Python` `python-telegram-bot` `OpenAI API (GPT-3.5)` `pandas` `NumPy` `Matplotlib`

## ▶️ How to Run

### Step 1 — Get a Telegram Bot Token
1. Open Telegram → search **@BotFather**
2. Send `/newbot` → give it a name
3. Copy the token it gives you

### Step 2 — Get OpenAI API Key
1. Go to platform.openai.com → API Keys
2. Create a new key → copy it

### Step 3 — Add your keys to bot.py
Open `bot.py` and replace:
```python
TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
OPENAI_API_KEY  = "YOUR_OPENAI_API_KEY"
```

### Step 4 — Add sample data
Copy `sales.csv` and `customers.csv` into a `data/` folder.

### Step 5 — Run the bot
```bash
pip install -r requirements.txt
python bot.py
```

Then open Telegram, find your bot, and send `/start`!

## 💬 Example Usage
```
You:  /ask What is the average monthly charge?
Bot:  🤖 AI Answer: The average monthly charge is $69.45...

You:  /chart
Bot:  📊 [sends revenue chart image]

You:  /top
Bot:  🏆 Top Products: Laptop $1.2M, Phone $980K...
```

## 📁 Project Structure
```
project5-telegram-bot/
├── data/
│   ├── sales.csv
│   └── customers.csv
├── bot.py              ← main bot script
├── requirements.txt
└── README.md
```
