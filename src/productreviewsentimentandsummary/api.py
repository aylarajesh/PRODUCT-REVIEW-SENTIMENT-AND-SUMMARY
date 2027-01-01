# FastAPI: use the Product Review Sentiment & Summary workflow over the web
# Start it with:  PYTHONPATH=src uvicorn productreviewsentimentandsummary.api:api --reload
# Then open http://localhost:8000/docs to try the endpoints in your browser
from typing import Literal, get_args

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

# Both pipelines from src/productreviewsentimentandsummary/pipeline.py
from productreviewsentimentandsummary.pipeline import pipeline as full_review_chain
from productreviewsentimentandsummary.pipeline import workflow as core_review_chain

api = FastAPI(title="Product Review Sentiment & Summary API")


# Input schema: rejects empty reviews and reviews over 5000 characters
class Review(BaseModel):
    review: str = Field(min_length=1, max_length=5000)


# Allowed labels from your Colab chains ("unknown" handles unexpected LLM outputs)
Sentiment = Literal["positive", "negative", "neutral", "mixed", "unknown"]
Severity = Literal["low", "medium", "high", "critical", "unknown"]
Spam = Literal["spam", "not_spam", "unknown"]
Topic = Literal[
    "product_quality",
    "delivery",
    "customer_service",
    "pricing",
    "features",
    "other",
]


# Output schema for the core 4-chain workflow (Project Intern.ipynb)
class ReviewSummaryResponse(BaseModel):
    sentiment: Sentiment
    sentiment_score: float = Field(ge=0.0, le=1.0)
    key_points: list[str]
    summary: str = Field(min_length=1)

    @field_validator("sentiment", mode="before")
    @classmethod
    def check_sentiment(cls, value):
        cleaned = str(value).lower().strip(" .\"'*\n")
        return cleaned if cleaned in get_args(Sentiment) else "unknown"

    @field_validator("sentiment_score", mode="before")
    @classmethod
    def clamp_score(cls, value):
        try:
            score = float(value)
            return max(0.0, min(1.0, score))
        except (TypeError, ValueError):
            return 0.5


# Output schema for the extended 7-chain pipeline (includes severity, spam, topics)
class FullReviewResponse(ReviewSummaryResponse):
    severity: Severity
    spam: Spam
    topics: list[Topic]

    @field_validator("severity", mode="before")
    @classmethod
    def check_severity(cls, value):
        cleaned = str(value).lower().strip(" .\"'*\n")
        return cleaned if cleaned in get_args(Severity) else "unknown"

    @field_validator("spam", mode="before")
    @classmethod
    def check_spam(cls, value):
        cleaned = str(value).lower().strip(" .\"'*\n")
        return cleaned if cleaned in get_args(Spam) else "unknown"

    @field_validator("topics", mode="before")
    @classmethod
    def check_topics(cls, topics):
        if not isinstance(topics, list):
            return ["other"]
        fixed = []
        for topic in topics:
            cleaned = str(topic).lower().strip(" .\"'*\n")
            fixed.append(cleaned if cleaned in get_args(Topic) else "other")
        return list(dict.fromkeys(fixed))  # remove duplicates, keep order


# Health check endpoint
@api.get("/health")
def health():
    return {"status": "ok"}


# Core 4-chain workflow: matches Project Intern.ipynb output exactly
@api.post("/review", response_model=ReviewSummaryResponse)
def analyze_review(item: Review):
    return core_review_chain.invoke({"review": item.review})


# Extended 7-chain pipeline: adds severity, spam, and topics
@api.post("/review/full", response_model=FullReviewResponse)
def analyze_review_full(item: Review):
    return full_review_chain.invoke({"review": item.review})


# Batch endpoint: processes multiple reviews with max_concurrency=2 for Gemini limits
@api.post("/reviews", response_model=list[FullReviewResponse])
def analyze_many_reviews(items: list[Review]):
    inputs = [{"review": item.review} for item in items]
    results = full_review_chain.batch(
        inputs,
        config={"max_concurrency": 2},
    )

    # Sort critical/high severity reviews to the top
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "unknown": 4}
    return sorted(
        results,
        key=lambda r: order.get(str(r.get("severity", "unknown")).lower().strip(), 4),
    )