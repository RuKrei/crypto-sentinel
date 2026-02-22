from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    """Speichert Telegram-User, die den Bot abonniert haben."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, nullable=False)
    username = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Trade(Base):
    """Speichert aktive und historische Trades."""
    __tablename__ = 'trades'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False) # Verweis auf telegram_id
    symbol = Column(String, nullable=False)  # z.B. BTC/USDT
    entry_price = Column(Float, nullable=False)
    amount = Column(Float, nullable=True)    # Optional: Menge
    status = Column(String, default='OPEN')  # OPEN, CLOSED, CANCELED
    entry_time = Column(DateTime, default=datetime.utcnow)
    close_time = Column(DateTime, nullable=True)
    close_price = Column(Float, nullable=True)
    profit_percent = Column(Float, nullable=True)

def init_db(db_url='sqlite:///data/crypto_sentinel.sqlite'):
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    return engine
