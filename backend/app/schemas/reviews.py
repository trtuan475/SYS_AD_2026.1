"""Schema của Review (U9), theo Review, ReviewSummary, ReviewInput, ReviewEligibility trong openapi.yaml."""

from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from app.schemas.base import CamelModel

COMMENT_MAX = 1000


class ReviewInput(CamelModel):
    product_id: int = Field(ge=1)
    rating: int = Field(ge=1, le=5)
    comment: str | None = None

    @field_validator("comment")
    @classmethod
    def _comment(cls, value: str | None) -> str | None:
        if value is not None and len(value) > COMMENT_MAX:
            raise ValueError(f"Nhận xét tối đa {COMMENT_MAX} ký tự")
        return value


class Review(CamelModel):
    """Không có email hay user_id của người viết."""

    review_id: int
    product_id: int
    rating: int
    comment: str | None = None
    author_name: str
    created_at: datetime


class ReviewResponse(CamelModel):
    review: Review


class ReviewSummary(CamelModel):
    average_rating: float
    total_reviews: int
    rating_counts: dict[str, int]


class ReviewPageMeta(CamelModel):
    page: int
    limit: int
    total: int


class ReviewListResponse(CamelModel):
    items: list[Review]
    summary: ReviewSummary
    meta: ReviewPageMeta


class ReviewEligibility(CamelModel):
    product_id: int
    product_name: str
    image_url: str | None = None
    variant_label: str | None = None
    can_review: bool
    reason: Literal["ORDER_NOT_DELIVERED", "ALREADY_REVIEWED"] | None = None
    existing_review: Review | None = None


class ReviewEligibilityResponse(CamelModel):
    order_id: int
    items: list[ReviewEligibility]
