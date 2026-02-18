from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class NewsArticle(BaseModel):
    headline: str
    url: str
    published_at: datetime
    source: str
    summary: Optional[str] = None

    @property
    def id(self) -> str:
        # Generate a deterministic ID based on the URL hash
        import hashlib
        return hashlib.md5(self.url.encode("utf-8")).hexdigest()

class TickerNewsState(BaseModel):
    """
    Holds the compressed state for Firestore and FinBERT model
    """
    ticker: str
    last_updated: datetime
    articles: List[NewsArticle] = Field(default_factory=list)

    def merge(self, new_articles: List[NewsArticle]):
        """
        Merges new articles with existing, removing dedups and sorting
        """
        existing_ids = {a.id for a in self.articles}

        for article in new_articles:
            if article.id not in existing_ids:
                self.articles.append(article)
                existing_ids.add(article.id)

        # Sort newest first
        self.articles.sort(key= lambda x: x.published_at, reverse=True)

        # Update newest date
        if self.articles:
            self.last_updated = max(self.last_updated, self.articles[0].published_at)

class ShortTermSentiment(BaseModel):
    category: str  # positive / negative / neutral
    score: float = Field(..., ge=-1.0, le=1.0)  # [-1.0, 1.0]


class N8NResponse(BaseModel):
    shortTermSentiment: ShortTermSentiment



