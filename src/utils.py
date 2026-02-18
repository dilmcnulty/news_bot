import gzip
import json
from typing import List, Any
from .models import NewsArticle
from datetime import datetime

def json_convert(obj: Any):
    if isinstance(obj, datetime):
        return obj.isoformat()
    return TypeError(f"Type {type(obj)} is not JSON serializable")

def compress_articles(articles: List[NewsArticle]) -> bytes:
    """
    Pydantic model -> JSON -> gzipped bytes
    """
    # model -> python dict
    data = [article.model_dump() for article in articles]
    # dict -> json
    json_str = json.dumps(data, default = json_convert)

    return gzip.compress(json_str.encode('utf-8'))

def decompress_articles(compressed: bytes) -> List[NewsArticle]:
    """
    gzipped -> JSON -> pydantic model
    """
    if not compressed:
        return []

    try:
        # bytes -> string
        json_str = gzip.decompress(compressed).decode('utf-8')
        # string -> json
        raw_data = json.loads(json_str)
        # validate & hydrate to pydantic model
        return [NewsArticle(**item) for item in raw_data]
    except Exception as e:
        print(f"Error decompressing {compressed}: {e}")
        return []