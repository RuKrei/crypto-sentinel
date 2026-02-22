import feedparser
import logging
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)

# Gute RSS-Feeds für Crypto
RSS_FEEDS = {
    'CoinDesk': 'https://www.coindesk.com/arc/outboundfeeds/rss/',
    'CoinTelegraph': 'https://cointelegraph.com/rss',
    'CryptoPotato': 'https://cryptopotato.com/feed/',
    # 'Decrypt': 'https://decrypt.co/feed' (oft sehr viel Noise)
}

class NewsFetcher:
    def __init__(self):
        self.feeds = RSS_FEEDS

    def get_latest_headlines(self, limit=10, max_age_hours=4):
        """
        Holt die neuesten Schlagzeilen aus allen konfigurierten RSS-Feeds.
        
        Args:
            limit (int): Maximale Anzahl an Headlines.
            max_age_hours (int): Wie alt dürfen die News sein? (Standard: 4h)
            
        Returns:
            list[str]: Liste von Headlines, bereinigt.
        """
        headlines = []
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        for name, url in self.feeds.items():
            try:
                logger.info(f"Fetching news from {name}...")
                feed = feedparser.parse(url)
                
                for entry in feed.entries:
                    # Datum prüfen (Published)
                    # feedparser normalisiert das Datum meistens in entry.published_parsed
                    if hasattr(entry, 'published_parsed'):
                        pub_date = datetime(*entry.published_parsed[:6])
                        if pub_date < cutoff_time:
                            continue # Zu alt
                    
                    # Titel bereinigen
                    title = self._clean_text(entry.title)
                    if title:
                        headlines.append(title)
                        
            except Exception as e:
                logger.error(f"Error fetching {name}: {e}")
                
        # Deduplizierung (manchmal haben Feeds gleiche News)
        unique_headlines = list(set(headlines))
        
        # Sortieren? Eher nicht nötig für Sentiment.
        # Aber wir limitieren die Menge für den LLM-Context
        return unique_headlines[:limit]

    def _clean_text(self, text):
        """Entfernt HTML-Tags und unnötige Whitespaces."""
        # Einfaches Regex für Tags
        text = re.sub('<[^<]+?>', '', text)
        return text.strip()

if __name__ == "__main__":
    # Test-Run
    nf = NewsFetcher()
    news = nf.get_latest_headlines()
    print(f"Found {len(news)} headlines:")
    for n in news:
        print(f"- {n}")
