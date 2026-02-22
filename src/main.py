# main.py
import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from bot import start_bot
from analysis import run_market_scan
from data.config import load_config

# Logging konfigurieren
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting Crypto Sentinel...")
    
    # 1. Konfiguration laden (.env)
    config = load_config()
    
    # 2. Scheduler initialisieren
    scheduler = AsyncIOScheduler()
    
    # Job A: Alle 15 Minuten Markt scannen
    scheduler.add_job(
        run_market_scan, 
        'interval', 
        minutes=15, 
        id='market_scan_job',
        args=[config]
    )
    
    # Job B: Jede Minute aktive Trades überwachen
    # scheduler.add_job(
    #     monitor_trades, 
    #     'interval', 
    #     minutes=1, 
    #     id='trade_monitor_job'
    # )
    
    scheduler.start()
    logger.info("Scheduler started.")

    # 3. Telegram Bot starten (blockiert, bis Bot stoppt)
    await start_bot(config['TELEGRAM_TOKEN'])

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
