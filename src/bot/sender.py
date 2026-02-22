from telegram import Bot
import logging

logger = logging.getLogger(__name__)

async def send_signal_alert(token, chat_id, message):
    """
    Sendet eine Alarm-Nachricht via Telegram.
    
    Args:
        token (str): Telegram Bot Token
        chat_id (str): Chat ID des Users (müssen wir uns irgendwo merken!)
        message (str): Die Nachricht
    """
    try:
        bot = Bot(token=token)
        await bot.send_message(chat_id=chat_id, text=message)
        logger.info(f"Signal sent to {chat_id}")
    except Exception as e:
        logger.error(f"Failed to send Telegram alert: {e}")
