import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# BOT TOKEN
TOKEN = "8687766716:AAGNQyTMnDkrumcBH_m0298s_bAKp4kke2Y"

# Data storage
filters_db = {}       # For /filter
blocked_words = set() # For /block
leaderboard = {}      # For invite leaderboard
captcha_data = {}     # Track captcha for new members

WELCOME_TEXT = (
    "Welcome community to NovaZoneXi Protection Bot — "
    "the first community-driven anime universe!"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Help", callback_data="help_main")],
        [InlineKeyboardButton("Add to Group", url="https://t.me/YourBotUsername?startgroup=true")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(WELCOME_TEXT, reply_markup=reply_markup)

async def help_main_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    help_text = (
        "/filter <word> <response> - Save filter word\n"
        "/block <word> - Block a word\n"
        "/ban <user> - Ban user\n"
        "/mute <user> <time> - Mute user\n"
        "/unban <user> - Unban user\n"
        "/warn <user> - Warn user\n"
        "/report <user> <reason> - Report user to admins\n"
        "/invite - Generate invite link\n"
        "/lb - Show leaderboard\n"
        "/tagall - Tag all members\n"
    )
    await query.message.reply_text(help_text)

# Command: /filter <word> <response>
async def add_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /filter <word> <response>")
        return
    word = context.args[0].lower()
    response = " ".join(context.args[1:])
    filters_db[word] = response
    await update.message.reply_text(f"Filter saved for '{word}'.")

# Command: /block <word>
async def add_block(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 1:
        await update.message.reply_text("Usage: /block <word>")
        return
    word = context.args[0].lower()
    blocked_words.add(word)
    await update.message.reply_text(f"Blocked word '{word}' added.")

# Monitor messages
async def monitor_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return
    text = msg.text.lower() if msg.text else ""
    user = msg.from_user

    # Check blocked words
    for word in blocked_words:
        if word in text:
            try:
                await msg.reply_text(f"{user.first_name}, '{word}' is blocked!")
                await msg.delete()
            except:
                pass
            return

    # Check filter words
    for word, resp in filters_db.items():
        if word in text:
            await msg.reply_text(f"{word}: {resp}")
            return

# Main function
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("filter", add_filter))
    app.add_handler(CommandHandler("block", add_block))
    app.add_handler(MessageHandler(filters.ALL, monitor_messages))
    app.add_handler(CallbackQueryHandler(help_main_callback, pattern="help_main"))

    print("Bot is running... ✅")
    app.run_polling()

if __name__ == "__main__":
    main()