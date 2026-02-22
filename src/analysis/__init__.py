import logging
import asyncio
from sqlalchemy.orm import sessionmaker
from db.models import User, init_db
from data.binance_api import BinanceClient
from data.news_feed import NewsFetcher
from analysis.technical import analyze_tech_signals
from analysis.sentiment import SentimentAnalyzer
from bot.sender import send_signal_alert

logger = logging.getLogger(__name__)

WATCHLIST = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'DOGE/USDT']

# DB Setup für den Scheduler (damit er User lesen kann)
engine = init_db()
Session = sessionmaker(bind=engine)

async def run_market_scan(config):
    """
    Der Haupt-Job des Schedulers (alle 15 Min).
    
    1. Holt Daten von Binance
    2. Prüft Tech-Signale (RSI, MACD)
    3. Wenn Tech gut -> Fragt AI nach Sentiment
    4. Wenn beides gut -> Sendet Alarm an alle User
    """
    logger.info("Running market scan...")
    
    binance = BinanceClient(config['BINANCE_API_KEY'], config['BINANCE_SECRET'])
    sentiment_ai = SentimentAnalyzer(ollama_url=config['OLLAMA_URL'])
    news_fetcher = NewsFetcher()
    
    # User laden, die aktiv sind
    session = Session()
    users = session.query(User).filter_by(is_active=True).all()
    user_ids = [u.telegram_id for u in users]
    session.close()

    if not user_ids:
        logger.warning("No active users found. Skipping scan.")
        return

    for symbol in WATCHLIST:
        try:
            # A. Technische Analyse
            # ---------------------
            df = binance.fetch_candles(symbol, timeframe='15m', limit=100)
            tech_result = analyze_tech_signals(df)
            
            # Filter: Nur weitermachen, wenn Tech-Score interessant ist
            if 40 <= tech_result['score'] <= 60:
                logger.info(f"{symbol}: Neutral ({tech_result['score']}). Skipping.")
                continue
                
            logger.info(f"{symbol}: Signal! Score: {tech_result['score']}")
            
            # B. Sentiment Analyse
            # --------------------
            headlines = news_fetcher.get_latest_headlines(limit=5, max_age_hours=4)
            if not headlines:
                sentiment = {'score': 0.0, 'reason': "No recent news"}
            else:
                sentiment = sentiment_ai.analyze_news(headlines)
            
            # C. Synthese & Entscheidung
            # --------------------------
            sent_score_norm = (sentiment['score'] + 1) * 50
            final_score = (tech_result['score'] * 0.7) + (sent_score_norm * 0.3)
            
            logger.info(f"FINAL SCORE for {symbol}: {final_score:.1f}%")
            
            # D. Alarm senden
            # ---------------
            if final_score > 75:
                msg = (
                    f"🚀 BUY SIGNAL: {symbol}\n"
                    f"Confidence: {final_score:.1f}%\n"
                    f"Price: {tech_result['indicators']['price']}\n"
                    f"Tech: {tech_result['score']} (RSI: {tech_result['indicators']['rsi']:.1f})\n"
                    f"AI: {sentiment['reason']}"
                )
                logger.warning(msg)
                
                # An alle User senden
                for chat_id in user_ids:
                    await send_signal_alert(config['TELEGRAM_TOKEN'], chat_id, msg)
                
        except Exception as e:
            logger.error(f"Error scanning {symbol}: {e}")
