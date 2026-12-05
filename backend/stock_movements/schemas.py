from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

MovementType = Literal["IN", "OUT", "ADJUST"]
MovementNote = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]


class StockMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    movement_type: MovementType
    quantity: int = Field(strict=True)
    note: MovementNote

    @model_validator(mode="after")
    def validate_quantity_direction(self):
        if self.movement_type in ("IN", "OUT") and self.quantity <= 0:
            raise ValueError("IN and OUT quantities must be positive")
        if self.movement_type == "ADJUST" and self.quantity == 0:
            raise ValueError("ADJUST quantity cannot be zero")
        return self


class StockMovementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    movement_type: MovementType
    quantity: int
    stock_after: int
    note: str
    created_at: datetime