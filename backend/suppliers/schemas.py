from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

SupplierName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
]
SupplierPhone = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=30),
]
SupplierEmail = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=255),
]
SupplierAddress = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=2000),
]


class SupplierCreate(BaseModel):
    name: SupplierName
    phone: SupplierPhone | None = None
    email: SupplierEmail | None = None
    address: SupplierAddress | None = None


class SupplierUpdate(BaseModel):
    name: SupplierName
    phone: SupplierPhone | None = None
    email: SupplierEmail | None = None
    address: SupplierAddress | None = None


class SupplierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str | None
    email: str | None
    address: str | None