from typing import Literal

from pydantic import Field

from app.schemas.base import CamelModel
from app.schemas.catalog import ProductSummaryOut


class ActivityCreate(CamelModel):
    product_id: int = Field(ge=1, le=2**63 - 1)
    activity_type: Literal["VIEW"]


class RecommendationsOut(CamelModel):
    items: list[ProductSummaryOut]
    source: Literal["PERSONALIZED", "BEST_SELLERS"]
