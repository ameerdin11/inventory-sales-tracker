from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ProductName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
]
ProductSKU = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=64),
]


class ProductCreate(BaseModel):
    name: ProductName
    sku: ProductSKU
    selling_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    cost_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    reorder_level: int = Field(ge=0)
    category_id: int = Field(gt=0)
    supplier_id: int = Field(gt=0)


class ProductUpdate(BaseModel):
    name: ProductName
    sku: ProductSKU
    selling_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    cost_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    reorder_level: int = Field(ge=0)
    category_id: int = Field(gt=0)
    supplier_id: int = Field(gt=0)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sku: str
    selling_price: Decimal
    cost_price: Decimal
    quantity: int
    reorder_level: int
    category_id: int
    supplier_id: int