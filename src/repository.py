import logging
from typing import Optional
from google.cloud import firestore
from .models import TickerNewsState
from .utils import compress_articles, decompress_articles

logger = logging.getLogger(__name__)

class FirestoreRepository:
    def __init__(self, project_id: str = "your-project-id"):
        self.db = firestore.Client(project=project_id, database="market-news")
        self.collection = "market_news"

    def get_ticker_state_from_db(self, ticker: str) -> Optional[TickerNewsState]:
        """
        Fetches data, unzips it
        :param ticker: ticker to fetch market news for
        :return: domain object TickerNewsState
        """
        print(f"get_ticker_state_from_db: {ticker}")
        doc_ref = self.db.collection(self.collection).document(ticker)
        doc = doc_ref.get()

        if not doc.exists:
            return None

        data = doc.to_dict()
        if not data or 'compressed' not in data:
            return None

        articles = decompress_articles(data['compressed'])

        return TickerNewsState(
            ticker = ticker,
            last_updated = data.get('last_updated'),
            articles = articles
        )

    def save_ticker_state_to_db(self, state: TickerNewsState):
        """
        zips the articles and saves the compressed bytes
        :param state: ticker news state to compress & store
        :return: nothing
        """
        print(f"save_ticker_state_to_db: {state}")
        doc_ref = self.db.collection(self.collection).document(state.ticker)

        compressed = compress_articles(state.articles)

        payload = {
            "ticker": state.ticker,
            "last_updated": state.last_updated,
            "compressed": compressed,
            "article_count": len(state.articles)
        }

        # upsert
        doc_ref.set(payload, merge = True)
        logger.info(f"Saved {state.ticker} to Firestore for {len(state.articles)} articles")