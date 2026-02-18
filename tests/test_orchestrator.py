import pytest
from unittest.mock import Mock
from datetime import datetime, timezone, timedelta
from src.orchestrator import NewsOrchestrator
from src.models import TickerNewsState, NewsArticle

@pytest.fixture
def orchestrator_setup():
    # setup mocks
    mock_manager = Mock()
    mock_client = Mock()
    mock_client.fetch_news.return_value = []
    orch = NewsOrchestrator(mock_manager, mock_client)
    return orch, mock_manager, mock_client

def test_orchestrator_skip(orchestrator_setup):
    orch, mock_manager, mock_client = orchestrator_setup

    # data is only 10 minutes old
    recent_time = datetime.now(timezone.utc) - timedelta(minutes = 10)
    mock_manager.get_ticker_state.return_value = TickerNewsState(
        ticker = "TSLA", last_updated = recent_time
    )

    orch.get_latest_news("TSLA")

    mock_client.fetch_news.assert_not_called()


def test_orchestrator_fetch(orchestrator_setup):
    orch, mock_manager, mock_client = orchestrator_setup

    # data is 2 hours old
    stale_time = datetime.now(timezone.utc) - timedelta(hours=2)
    state = TickerNewsState(ticker="TSLA", last_updated=stale_time)
    mock_manager.get_ticker_state.return_value = state

    news_list = [
        NewsArticle(
            headline="Test News",
            url="http://test.com",
            published_at=datetime.now(timezone.utc),
            source="A"
        )
    ]

    mock_client.fetch_news.return_value = news_list
    orch.get_latest_news("TSLA")

    mock_client.fetch_news.assert_called_once()