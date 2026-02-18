import pytest
from unittest.mock import MagicMock, Mock, patch
from datetime import datetime, timezone

from src.models import NewsArticle, TickerNewsState
from src.repository import FirestoreRepository

@pytest.fixture
def mock_firestore_client():
    """
    creates fake firestore client to avoid gcloud creds
    """
    mock_db = MagicMock()
    mock_collection = Mock()
    mock_document = Mock()

    mock_db.collection.return_value = mock_collection
    mock_collection.document.return_value = mock_document

    return mock_db, mock_document

@patch('src.repository.firestore.Client')
def test_full_save_load_cycle(mock_client_cls, mock_firestore_client):

    # setup mocks
    mock_db, mock_doc = mock_firestore_client
    mock_client_cls.return_value = mock_db
    repo = FirestoreRepository(project_id="test-project")
    repo.db = mock_db

    # mock data (from gemini)
    original_state = TickerNewsState(
        ticker = "NVDA",
        last_updated = datetime.now(timezone.utc),
        articles= [
            NewsArticle(
                headline="NVDA Skyrockets",
                url="https://finance.yahoo.com/nvda-1",
                published_at=datetime(2026, 2, 17, 10, 0, 0, tzinfo=timezone.utc),
                source="Yahoo"
            ),
            NewsArticle(
                headline="AI Bubble Bursts?",
                url="https://bloomberg.com/news/2",
                published_at=datetime(2026, 2, 17, 11, 0, 0, tzinfo=timezone.utc),
                source="Bloomberg"
            )
        ]
    )

    repo.save_ticker_state_to_db(original_state)

    # verify what was saved
    mock_doc.set.assert_called_once()
    saved_payload = mock_doc.set.call_args[0][0]

    print("\n---Saved Payload Validation---")
    print(f"Ticker: {saved_payload['ticker']}")
    print(f"# Bytes: {len(saved_payload['compressed'])} bytes")

    assert saved_payload['ticker'] == "NVDA"
    assert isinstance(saved_payload['compressed'], bytes)
    assert saved_payload['article_count'] == 2

    # We have to teach our mock what to return when .get() is called
    mock_snapshot = Mock()
    mock_snapshot.exists = True
    mock_snapshot.to_dict.return_value = saved_payload
    mock_doc.get.return_value = mock_snapshot

    loaded_state = repo.get_ticker_state_from_db("NVDA")
    print("\n---Loaded Payload Validation---")
    print(f"Original Articles: {len(original_state.articles)}")
    print(f"Loaded Articles: {len(loaded_state.articles)}")

    assert loaded_state.ticker == original_state.ticker
    assert len(loaded_state.articles) == 2
    assert loaded_state.articles[0].headline == original_state.articles[0].headline
    assert isinstance(loaded_state.articles[0].published_at, datetime)
    assert loaded_state.articles[0].published_at == original_state.articles[0].published_at