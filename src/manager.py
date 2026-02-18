from typing import Dict, Optional
from .models import TickerNewsState

class StateManager:
    def __init__(self, repository):
        """
        inject repository
        """
        self.repository = repository
        self._cache: Dict[str, TickerNewsState] = {}

    def get_ticker_state(self, ticker: str) -> Optional[TickerNewsState]:
        """
        retrieves a ticker state. checks memory first, then DB
        """
        if ticker in self._cache:
            return self._cache[ticker]

        state = self.repository.get_ticker_state_from_db(ticker)

        if state:
            self._cache[ticker] = state

        return state

    def save_state(self, state: TickerNewsState):
        """
        Updates the memory buffer and persists to Firestore
        """
        self._cache[state.ticker] = state
        self.repository.save_ticker_state_to_db(state)
