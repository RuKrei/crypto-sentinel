import requests
import logging
import json

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    def __init__(self, ollama_url='http://localhost:11434', model='llama3'):
        """
        Verbindet sich mit Ollama für die Sentiment-Analyse.
        """
        self.url = f"{ollama_url}/api/generate"
        self.model = model
        
    def analyze_news(self, headlines: list[str]):
        """
        Sendet eine Liste von News-Schlagzeilen an Ollama.
        Fragt nach einem Sentiment-Score von -1 (sehr negativ) bis +1 (sehr positiv).
        
        Args:
            headlines (list[str]): Die Schlagzeilen, z.B. ["Bitcoin crasht!", "ETH ETF genehmigt."]
            
        Returns:
            dict: {'score': float, 'reason': str}
        """
        if not headlines:
            return {'score': 0.0, 'reason': "No news found"}
            
        # Prompt Engineering ist wichtig!
        prompt = f"""
        Analyze the sentiment of the following crypto news headlines for a trading bot.
        Focus on whether the news is BULLISH (price up) or BEARISH (price down) for the crypto market.
        
        Headlines:
        {json.dumps(headlines, indent=2)}
        
        Output strictly in JSON format:
        {{
            "sentiment_score": <float between -1.0 and 1.0>,
            "reasoning": "<short explanation, max 2 sentences>"
        }}
        """
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json" # Ollama unterstützt JSON-Output!
        }
        
        try:
            logger.info(f"Sending {len(headlines)} headlines to Ollama...")
            response = requests.post(self.url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            # Der Inhalt ist im 'response' Feld als String
            content = json.loads(result['response'])
            
            return {
                'score': float(content.get('sentiment_score', 0.0)),
                'reason': content.get('reasoning', "Unknown")
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment with Ollama: {e}")
            return {'score': 0.0, 'reason': "AI Error"}
