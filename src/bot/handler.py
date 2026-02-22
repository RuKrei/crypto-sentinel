from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from sqlalchemy.orm import sessionmaker
from db.models import User, init_db
import logging

logger = logging.getLogger(__name__)

# DB-Setup
engine = init_db() # Nutzt Default 'sqlite:///data/crypto_sentinel.sqlite'
Session = sessionmaker(bind=engine)

MESSAGES = {
    'start': "👋 Hallo! Ich bin dein Crypto-Sentinel.\n\nIch scanne Binance nach Chancen und sage dir Bescheid.\nNutze /status um den aktuellen Bot-Zustand zu prüfen.",
    'status_ok': "✅ Bot läuft.\n\nZuletzt gescannt: {last_scan}\nAktive Trades: {trade_count}",
    'error': "❌ Ups, da lief was schief."
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Reagiert auf /start Befehl.
    Speichert den User in der Datenbank.
    """
    try:
        chat_id = update.effective_chat.id
        username = update.effective_user.username
        
        session = Session()
        
        # Check if user exists
        existing_user = session.query(User).filter_by(telegram_id=str(chat_id)).first()
        
        if not existing_user:
            new_user = User(telegram_id=str(chat_id), username=username, is_active=True)
            session.add(new_user)
            session.commit()
            logger.info(f"New user registered: {username} ({chat_id})")
        else:
            logger.info(f"Existing user: {username} ({chat_id})")
        
        session.close()

        await context.bot.send_message(
            chat_id=chat_id,
            text=MESSAGES['start']
        )
    except Exception as e:
        logger.error(f"Error in /start handler: {e}")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Zeigt den aktuellen Status (Dummy für jetzt).
    """
    # Später holen wir hier echte Daten aus der DB
    msg = MESSAGES['status_ok'].format(last_scan="Gerade eben", trade_count=0)
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=msg
    )

def setup_bot(token):
    """
    Initialisiert die Telegram-Applikation und registriert Handler.
    """
    application = ApplicationBuilder().token(token).build()
    
    # Befehls-Handler registrieren
    start_handler = CommandHandler('start', start)
    status_handler = CommandHandler('status', status)
    
    application.add_handler(start_handler)
    application.add_handler(status_handler)
    
    return application
