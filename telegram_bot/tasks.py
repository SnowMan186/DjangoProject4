import telegram.bot as telegram_bot

def send_message(chat_id, text):
    bot = telegram_bot.Bot(token=settings.TELEGRAM_BOT_TOKEN)
    bot.send_message(chat_id=chat_id, text=text)