"""
💬 Telegram Data Analytics Bot
================================
Message your bot on Telegram to get instant data insights.
Commands: /summary /sales /churn /top /chart /ask [question]
Tools: Python, python-telegram-bot, pandas, OpenAI, Matplotlib
"""

import logging
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import io
import os
from openai import OpenAI
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes
)

# ── Config ────────────────────────────────────────────────────────
TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"   # from @BotFather
OPENAI_API_KEY  = "YOUR_OPENAI_API_KEY"       # from platform.openai.com

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)

# ── Load Data ─────────────────────────────────────────────────────
def load_data():
    sales     = pd.read_csv("data/sales.csv", parse_dates=["Date"])
    customers = pd.read_csv("data/customers.csv")
    return sales, customers

# ── Helper: make chart → bytes ────────────────────────────────────
def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf

# ── Commands ──────────────────────────────────────────────────────

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = (
        "👋 *Welcome to the Data Analytics Bot!*\n\n"
        "I can give you instant insights from your data.\n\n"
        "*Commands:*\n"
        "📊 /summary — Overall data summary\n"
        "💰 /sales — Sales performance stats\n"
        "👥 /churn — Customer churn overview\n"
        "🏆 /top — Top products & regions\n"
        "📈 /chart — Generate a sales chart\n"
        "🤖 /ask [question] — Ask AI anything\n\n"
        "Try: `/ask What is the average monthly charge?`"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def summary(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    sales, customers = load_data()
    msg = (
        "📊 *Data Summary*\n\n"
        f"*Sales Dataset:*\n"
        f"• Total orders: {len(sales):,}\n"
        f"• Total revenue: ${sales['Revenue'].sum():,.0f}\n"
        f"• Date range: {sales['Date'].min().date()} → {sales['Date'].max().date()}\n"
        f"• Products: {sales['Product'].nunique()}\n"
        f"• Regions: {sales['Region'].nunique()}\n\n"
        f"*Customer Dataset:*\n"
        f"• Total customers: {len(customers):,}\n"
        f"• Churn rate: {customers['Churn'].mean():.1%}\n"
        f"• Avg monthly charge: ${customers['MonthlyCharges'].mean():.2f}\n"
        f"• Avg tenure: {customers['Tenure'].mean():.1f} months"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def sales_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    sales, _ = load_data()
    by_region  = sales.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
    by_product = sales.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
    best_sp    = sales.groupby("Salesperson")["Revenue"].sum().idxmax()

    region_lines  = "\n".join([f"  • {r}: ${v:,.0f}" for r, v in by_region.items()])
    product_lines = "\n".join([f"  • {p}: ${v:,.0f}" for p, v in by_product.items()])

    msg = (
        "💰 *Sales Performance*\n\n"
        f"*Revenue by Region:*\n{region_lines}\n\n"
        f"*Revenue by Product:*\n{product_lines}\n\n"
        f"🏆 Top Salesperson: *{best_sp}*\n"
        f"📦 Total Units Sold: {sales['UnitsSold'].sum():,}\n"
        f"↩️ Return Rate: {sales['ReturnFlag'].mean():.1%}"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def churn_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    _, customers = load_data()
    churn_rate   = customers["Churn"].mean()
    churned      = customers[customers["Churn"] == 1]
    not_churned  = customers[customers["Churn"] == 0]

    msg = (
        "👥 *Customer Churn Overview*\n\n"
        f"• Total customers: {len(customers):,}\n"
        f"• Churned: {len(churned):,} ({churn_rate:.1%})\n"
        f"• Retained: {len(not_churned):,} ({1-churn_rate:.1%})\n\n"
        f"*Churned customers:*\n"
        f"• Avg tenure: {churned['Tenure'].mean():.1f} months\n"
        f"• Avg monthly charge: ${churned['MonthlyCharges'].mean():.2f}\n"
        f"• Avg support calls: {churned['NumSupportCalls'].mean():.1f}\n\n"
        f"*Retained customers:*\n"
        f"• Avg tenure: {not_churned['Tenure'].mean():.1f} months\n"
        f"• Avg monthly charge: ${not_churned['MonthlyCharges'].mean():.2f}"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def top(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    sales, customers = load_data()

    top_products = sales.groupby("Product")["Revenue"].sum().sort_values(ascending=False).head(3)
    top_regions  = sales.groupby("Region")["Revenue"].sum().sort_values(ascending=False).head(3)

    prod_lines = "\n".join([f"  {i+1}. {p}: ${v:,.0f}" for i, (p, v) in enumerate(top_products.items())])
    reg_lines  = "\n".join([f"  {i+1}. {r}: ${v:,.0f}" for i, (r, v) in enumerate(top_regions.items())])

    msg = (
        "🏆 *Top Performers*\n\n"
        f"*Top 3 Products by Revenue:*\n{prod_lines}\n\n"
        f"*Top 3 Regions by Revenue:*\n{reg_lines}\n\n"
        f"*Highest single order:* ${sales['Revenue'].max():,.0f}\n"
        f"*Best quarter:* Q{sales.groupby('Quarter')['Revenue'].sum().idxmax()}"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def chart(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📈 Generating chart...")
    sales, _ = load_data()

    monthly = sales.groupby("Month")["Revenue"].sum()
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    # Monthly trend
    axes[0].plot(monthly.index, monthly.values, marker="o", color="steelblue", linewidth=2)
    axes[0].fill_between(monthly.index, monthly.values, alpha=0.15, color="steelblue")
    axes[0].set_xticks(monthly.index)
    axes[0].set_xticklabels([month_names[m] for m in monthly.index], rotation=45)
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x/1000:.0f}K"))
    axes[0].set_title("Monthly Revenue Trend")
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    # Product bar
    prod = sales.groupby("Product")["Revenue"].sum().sort_values(ascending=False)
    axes[1].bar(prod.index, prod.values, color="teal")
    axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x/1000:.0f}K"))
    axes[1].set_title("Revenue by Product")
    plt.xticks(rotation=15)

    plt.tight_layout()
    buf = fig_to_bytes(fig)
    await update.message.reply_photo(photo=buf, caption="📊 Sales Dashboard Charts")


async def ask(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    question = " ".join(ctx.args)
    if not question:
        await update.message.reply_text("Please add a question!\nExample: `/ask What is the average revenue?`", parse_mode="Markdown")
        return

    await update.message.reply_text("🤖 Thinking...")
    sales, customers = load_data()

    context = f"""
Sales data summary:
{sales.describe().to_string()}

Customer data summary:
{customers.describe().to_string()}

Sales columns: {list(sales.columns)}
Customer columns: {list(customers.columns)}
Total revenue: ${sales['Revenue'].sum():,.0f}
Churn rate: {customers['Churn'].mean():.1%}
"""
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"You are a data analyst assistant. Answer questions about the dataset concisely. Use specific numbers. Keep answers under 200 words.\n\nData context:\n{context}"},
            {"role": "user", "content": question}
        ],
        max_tokens=300
    )
    answer = response.choices[0].message.content
    await update.message.reply_text(f"🤖 *AI Answer:*\n\n{answer}", parse_mode="Markdown")


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if any(w in text for w in ["sales", "revenue", "money"]):
        await sales_stats(update, ctx)
    elif any(w in text for w in ["churn", "customer", "leave"]):
        await churn_stats(update, ctx)
    elif any(w in text for w in ["top", "best", "highest"]):
        await top(update, ctx)
    elif any(w in text for w in ["chart", "graph", "plot"]):
        await chart(update, ctx)
    else:
        await update.message.reply_text(
            "I didn't understand that. Try these commands:\n"
            "/summary /sales /churn /top /chart\n"
            "or /ask [your question]"
        )


# ── Main ──────────────────────────────────────────────────────────
def main():
    print("🤖 Bot starting...")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start",   start))
    app.add_handler(CommandHandler("summary", summary))
    app.add_handler(CommandHandler("sales",   sales_stats))
    app.add_handler(CommandHandler("churn",   churn_stats))
    app.add_handler(CommandHandler("top",     top))
    app.add_handler(CommandHandler("chart",   chart))
    app.add_handler(CommandHandler("ask",     ask))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ Bot is running! Open Telegram and message your bot.")
    app.run_polling()

if __name__ == "__main__":
    main()
