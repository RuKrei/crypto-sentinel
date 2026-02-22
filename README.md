# Crypto-Sentinel 🦅

**Your AI-powered crypto trading assistant.**

Crypto-Sentinel is a local, privacy-focused trading bot that runs on your machine (optimized for Apple Silicon / M1 Max). It combines **Technical Analysis** (RSI, MACD) with **AI Sentiment Analysis** (local LLM via Ollama) to find high-probability trade setups.

## 🚀 Features

*   **Hybrid Analysis:** Fuses hard math (Technical Indicators) with soft data (News Sentiment).
*   **Local Intelligence:** Uses **Ollama** (Llama 3, Mistral) locally – no API costs, total privacy.
*   **Real-time Alerts:** Sends actionable signals via **Telegram** ("Buy ETH? Confidence: 85%").
*   **Smart Scheduling:** Scans the market every 15 minutes (configurable).
*   **Database:** Tracks users and (soon) trade performance in SQLite.

## 🛠 Prerequisites

*   **Python 3.11+** (or Docker)
*   **Ollama** running locally (`ollama serve`)
*   **Telegram Bot Token** (from @BotFather)
*   **Binance Account** (API Key & Secret, Read-only is fine for scanning)

## 📦 Installation

### Option A: Local (Recommended for Dev/Mac M1)

1.  **Clone & Setup:**
    ```bash
    git clone https://github.com/yourusername/crypto-sentinel.git
    cd crypto-sentinel
    
    # Install dependencies with Poetry
    poetry install
    ```

2.  **Configure Environment:**
    ```bash
    cp .env.example .env
    # Edit .env and add your API keys!
    ```

3.  **Start Ollama:**
    Ensure you have a model pulled (e.g., Llama 3):
    ```bash
    ollama pull llama3
    ollama serve
    ```

4.  **Run:**
    ```bash
    poetry run python src/main.py
    ```

### Option B: Docker

1.  **Build & Run:**
    ```bash
    docker-compose up --build
    ```
    *Note:* The container connects to your host's Ollama via `host.docker.internal`.

## ⚙️ Configuration (.env)

| Variable | Description |
| :--- | :--- |
| `TELEGRAM_TOKEN` | Your Telegram Bot Token. |
| `BINANCE_API_KEY` | Binance API Public Key. |
| `BINANCE_SECRET` | Binance API Secret. |
| `OLLAMA_URL` | URL to Ollama (default: `http://localhost:11434`). |
| `CHECK_INTERVAL_MIN` | How often to scan (default: 15). |

## 🧠 Architecture

*   **`src/analysis`**: The brain.
    *   `technical.py`: Calculates RSI, MACD, Bollinger Bands using `pandas-ta`.
    *   `sentiment.py`: Sends news headlines to Ollama for a -1 to +1 score.
    *   `__init__.py`: Combines both scores (70% Tech / 30% AI).
*   **`src/bot`**: The voice. Handles Telegram commands and alerts.
*   **`src/data`**: The senses. Fetches prices (CCXT) and news (RSS).
*   **`src/db`**: The memory. Stores users and active trades.

## ⚠️ Disclaimer

**This software is for educational purposes only.** Do not trade with money you cannot afford to lose. The AI makes probabilistic guesses, not guarantees. The authors are not responsible for financial losses.

---

*Built with ❤️ by Idrael & Rudi.*
