import os
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_403_FORBIDDEN
from dotenv import load_dotenv

from src.ai import SentimentAnaylzer
from src.repository import FirestoreRepository
from src.manager import StateManager
from src.clients import StockDataClient, FinnhubClient
from src.orchestrator import NewsOrchestrator
from src.models import ShortTermSentiment, N8NResponse

load_dotenv()
app = FastAPI(title = "News Bot")

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# set fake key for env since n8n cant retrieve OIDC token
REAL_API_KEY = os.getenv("SECRET_PASSWORD")
if not REAL_API_KEY:
    raise ValueError("Please set SECRET_PASSWORD environment variable")

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if api_key_header == REAL_API_KEY:
        return api_key_header
    else:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="Could not validate credentials"
        )

# dependency injection
project_id = os.getenv("GCP_PROJECT_ID")
if not project_id:
    raise ValueError("GCP_PROJECT_ID environment variable is not set")

repo = FirestoreRepository(project_id=project_id)
news_client = FinnhubClient()
state_manager = StateManager(repo)
orchestrator = NewsOrchestrator(state_manager=state_manager, news_client=news_client)

@app.get("/")
def health_check():
    """Simple check to return if server is running"""
    return {"status": "ok", "project": project_id}

@app.get("/sync/{ticker}")
def sync_ticker_news(ticker: str, force_api: bool = False, api_key: str = Depends(get_api_key)):
    """
    Triggers full pipeline:
    1. check firestore
    2. if necessary - fetch from stockdata
    3. save back to firestore
    """
    try:
        analyzer = SentimentAnaylzer.get_instance()
        state = orchestrator.get_latest_news(ticker, force_api)

        if not state.articles:
            return [{
                "shortTermSentiment": {
                    "category": "neutral",
                    "score": 0.0,
                }
            }]

        # Analyze news
        headlines = [a.headline for a in state.articles]
        print(f"Analyzing {len(headlines)} headlines for {ticker}")

        sentiment = analyzer.analyze_headlines(headlines)

        return [
            N8NResponse(
                shortTermSentiment=sentiment
            )
        ]
    except Exception as e:
        print(f"Error syncing {ticker}: {e}")
        raise HTTPException(status_code=500, detail=str(e))