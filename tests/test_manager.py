from unittest.mock import Mock
from datetime import datetime, timezone

from src.manager import StateManager
from src.models import TickerNewsState

def test_manager_uses_cache_before_db():
    # setup mocks
    mock_repo = Mock()
    manager = StateManager(mock_repo)

    state = TickerNewsState(ticker = "NVDA", last_updated=datetime.now(timezone.utc))

    mock_repo.get_ticker_state.return_value = state

    # ensure the repository is only fetched from once (meaning the cache is used the 2nd time)
    first_get = manager.get_ticker_state("NVDA")
    assert mock_repo.get_ticker_state_from_db.call_count == 1

    second_get = manager.get_ticker_state("NVDA")

    assert mock_repo.get_ticker_state_from_db.call_count == 1
    assert first_get == second_get
