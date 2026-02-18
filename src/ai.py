from typing import List, Dict
from transformers import pipeline

from src.models import ShortTermSentiment


class SentimentAnaylzer:
    _instance = None
    _pipeline = None

    @classmethod
    def get_instance(cls):
        """
        Singleton Pattern: ensure we only load the heavy AI model once
        """
        if cls._instance is None:
            cls._instance = SentimentAnaylzer()
        return cls._instance

    def __init__(self):
        if self._pipeline is not None:
            return
        print("Loading FinBERT...")
        self._pipeline = pipeline(
            task="sentiment-analysis",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert"
        )

    def analyze_headlines(self, headlines: List[str]) -> Dict[str, float]:
        """

        :param headlines: list of headlines ['stock up', 'stock down']
        :return: aggregated scores {'positive': 0.5, 'negative': 0.2, 'neutral': 0.1}
        """
        if not headlines:
            return {"positive": 0.0, "negative": 0.0, "neutral": 0.0}

        # send all headlines together
        results = self._pipeline(headlines)

        total_pos, total_neg, total_neut = 0, 0, 0

        for res in results:
            # FinBERT labels are 'positive', 'negative', 'neutral'\
            if res['label'] == 'positive':
                total_pos += res['score']
            elif res['label'] == 'negative':
                total_neg += res['score']
            else:
                total_neut += res['score']

        count = len(headlines)
        avg_pos = total_pos / count
        avg_neg = total_neg / count
        avg_neut = total_neut / count

        # The Intelligent Compound Formula
        compound_score = (avg_pos - avg_neg) / (avg_pos + avg_neg + avg_neut + 1e-9)

        # To keep it accurate:
        # If the compound score is strongly negative, the category should reflect that
        # even if 'neutral' had a higher raw frequency.
        if compound_score > 0.15:
            final_category = "positive"
        elif compound_score < -0.15:
            final_category = "negative"
        else:
            final_category = "neutral"

        return ShortTermSentiment(
            score = round(compound_score, 2),
            category = final_category,
        )