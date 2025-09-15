import logging
from datetime import datetime, timedelta
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

roadmap = []

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🌟 Welcome to Astro-Agent! Use /addevent to add roadmap events.")

async def addevent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        title = " ".join(args[:-1])
        scheduled_at = datetime.strptime(args[-1], "%Y-%m-%d-%H:%M")
        event = {"id": len(roadmap)+1, "title": title, "scheduled_at": scheduled_at, "user": update.message.chat_id}
        roadmap.append(event)
        await update.message.reply_text(f"✅ Event added: {title} at {scheduled_at}")
    except Exception as e:
        await update.message.reply_text("❌ Usage: /addevent <title> <YYYY-MM-DD-HH:MM>")

async def listevents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_events = [e for e in roadmap if e["user"] == update.message.chat_id]
    if not user_events:
        await update.message.reply_text("No events yet. Use /addevent.")
        return
    msg = "📅 Your events:\n"
    for e in user_events:
        msg += f"- {e['title']} on {e['scheduled_at']}\n"
    await update.message.reply_text(msg)

async def check_reminders(app: Application):
    now = datetime.now()
    for e in roadmap:
        if e.get("reminded"): continue
        if now + timedelta(days=3) >= e["scheduled_at"]:
            keyboard = [
                [InlineKeyboardButton("✅ Understood", callback_data=f"ack:{e['id']}:understood")],
                [InlineKeyboardButton("🔄 Generate Alternative Plan", callback_data=f"ack:{e['id']}:alt")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await app.bot.send_message(chat_id=e["user"],
                                       text=f"⏰ Reminder: {e['title']} scheduled for {e['scheduled_at']}",
                                       reply_markup=reply_markup)
            e["reminded"] = True

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, event_id, action = query.data.split(":")
    if action == "understood":
        await query.edit_message_text("✅ Logged as UNDERSTOOD. Good discipline!")
    elif action == "alt":
        await query.edit_message_text("🔮 Alternative Plan requested... [Astrology Window will reply here]")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addevent", addevent))
    app.add_handler(CommandHandler("listevents", listevents))
    app.add_handler(CallbackQueryHandler(button))
    app.job_queue.run_repeating(lambda ctx: check_reminders(app), interval=60, first=10)
    app.run_polling()

if __name__ == "__main__":
    main()
