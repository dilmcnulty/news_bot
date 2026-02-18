import pytest
from unittest.mock import patch, Mock
from datetime import datetime
from src.clients import StockDataClient

MOCK_API_RESPONSE = {
    "data": [
        {
            "title": "Mock News Title",
            "url": "https://example.com/news",
            "published_at": "2026-02-17T10:00:00Z",
            "source": "MockSource",
            "description": "Something happened."
        }
    ]
}

@patch('src.clients.requests.get')
def test_fetch_news_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = MOCK_API_RESPONSE
    mock_response.status_code = 200

    mock_get.return_value = mock_response

    with patch.dict('os.environ', {'STOCKDATA_API_KEY': 'fake-key'}):
        client = StockDataClient()

        articles = client.fetch_news("NVDA", datetime.now())

    assert isinstance(articles, list)
    assert len(articles) == 1
    article = articles[0]
    assert article.headline == MOCK_API_RESPONSE["data"][0]["title"]
    assert article.source == MOCK_API_RESPONSE["data"][0]["source"]
    assert isinstance(article.published_at, datetime)

    mock_get.assert_called_once()
    called_args = mock_get.call_args

    assert called_args[1]['params']['symbols'] == "NVDA"