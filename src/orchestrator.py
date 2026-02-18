from datetime import datetime, timezone, timedelta
from typing import List
from .models import TickerNewsState, NewsArticle
from .clients import BaseNewsClient
from .manager import StateManager

class NewsOrchestrator:
    def __init__(self, state_manager: StateManager, news_client: BaseNewsClient):
        self.state_manager = state_manager
        self.news_client = news_client

    def get_latest_news(self, ticker: str, force_api: bool) -> TickerNewsState:
        """
        Coordinates the flow: check firestore -> fetch if stale -> merge -> save
        """
        now = datetime.now(timezone.utc)

        # try to get existing state (lazy loads from DB via manager)
        state = self.state_manager.get_ticker_state(ticker)

        # no data in DB
        if not state or force_api:
            print(f"No existing data for {ticker} - retrieving 24h of news from StockData...")
            start_time = now - timedelta(hours=24)
            initial_articles = self.news_client.fetch_news(ticker, start_time)

            state = TickerNewsState(
                ticker = ticker,
                last_updated = now,
                articles=initial_articles,
            )
            self.state_manager.save_state(state)
            return state

        # If state has data find how old it is and hit API if necessary
        time_since_update = now - state.last_updated
        if time_since_update > timedelta(hours=1):
            print(f"\nData for {ticker} is {time_since_update.total_seconds() / 3600:.2f} hours old. Getting fresh news...")

            new_articles = self.news_client.fetch_news(ticker, state.last_updated)

            # merge with existing data and persist to state manager cache / firestore
            state.merge(new_articles)
            state.last_updated = now
            self.state_manager.save_state(state)
        else:
            print(f"\nData for {ticker} is fresh (updated {time_since_update.total_seconds() / 60:.2f}m ago).)")

        return state
