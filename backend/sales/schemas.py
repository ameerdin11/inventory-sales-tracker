from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SaleCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(strict=True, gt=0)


class SaleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    unit_cost: Decimal
    total_amount: Decimal
    created_at: datetime