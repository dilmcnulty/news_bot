import os
import requests
import logging
from abc import ABC, abstractmethod
from typing import List
from datetime import datetime, timezone
from dotenv import load_dotenv

from .models import NewsArticle

# load env vars
load_dotenv()
logger = logging.getLogger(__name__)

class BaseNewsClient(ABC):
    @abstractmethod
    def fetch_news(self, ticker: str, start_date: datetime) -> List[NewsArticle]:
        pass

class StockDataClient(BaseNewsClient):
    # Adapter for stockdata.org
    BASE_URL = "https://api.stockdata.org/v1/news/all"

    def __init__(self):
        self.api_key = os.getenv("STOCKDATA_API_KEY", "missing_key")
        if not self.api_key:
            raise ValueError("Stockdata API key not set")

    def fetch_news(self, ticker: str, start_date: datetime) -> List[NewsArticle]:
        print(f"Fetching StockData news for {ticker} from {start_date}...")
        params = {
            "symbols": ticker,
            "language": "en",
            "api_token": self.api_key,
        }

        if start_date:
            params["published_after"] = start_date.strftime('%Y-%m-%dT%H:%M:%S')

        try:
            resp = requests.get(self.BASE_URL, params=params, timeout = 10)
            resp.raise_for_status()
            params_formatted = "?" + "&".join(f"{key}={value}" for key, value in params.items())
            print(f"REQUEST: {self.BASE_URL+params_formatted} \nRESP.JSON(): {resp.json()}")
            data = resp.json()
            return self._parse_response(data)
        except Exception as e:
            logger.error(f"Failed to fetch news for {ticker}: {e}")
            return []

    # parse out response from stockdata response to internal NewsArticle model
    def _parse_response(self, data: dict) -> List[NewsArticle]:
        articles = []
        raw_list = data.get("data", [])
        print(f"_parse_response: Parsing {data}")
        for item in raw_list:
            try:
                article = NewsArticle(
                    headline = item.get("title"),
                    url = item.get("url"),
                    published_at = item.get("published_at"),
                    source = item.get("source"),
                    summary = item.get("description")
                )
                articles.append(article)
            except Exception as e:
                logger.warning(f"Failed to parse {item}: {e}")
                continue

        return articles

class FinnhubClient(BaseNewsClient):
    BASE_URL = "https://finnhub.io/api/v1/company-news"
    def __init__(self):
        self.api_key = os.getenv("FINNHUB_API_KEY", "missing_key")
        if not self.api_key:
            raise ValueError("Finnhub API key not set")\

    def fetch_news(self, ticker: str, start_date: datetime) -> List[NewsArticle]:
        if not self.api_key:
            logger.error("Finnhub API key not set")
            return []

        now = datetime.now()

        params = {
            "token": self.api_key,
            "symbol": ticker,
            "from": start_date.strftime('%Y-%m-%d'),
            "to": now.strftime('%Y-%m-%d')
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()  # Finnhub returns a List directly, not a dict with 'data' key
            return self._parse_response(data)
        except Exception as e:
            logger.error(f"Failed to fetch news from Finnhub for {ticker}: {e}")
            return []

    def _parse_response(self, raw_list: list) -> List[NewsArticle]:
        """
        Maps Finnhub's JSON format to our NewsArticle model.
        """
        articles = []
        for item in raw_list:
            try:
                # Finnhub sends 'datetime' as a Unix timestamp (integer)
                # We must convert it to a timezone-aware datetime object
                pub_date = datetime.fromtimestamp(item.get("datetime"), tz=timezone.utc)

                article = NewsArticle(
                    headline=item.get("headline"),
                    url=item.get("url"),
                    published_at=pub_date,
                    source=item.get("source"),
                    summary=item.get("summary")
                )
                articles.append(article)
            except Exception as e:
                logger.warning(f"Skipping malformed Finnhub article: {e}")
                continue

        return articles

