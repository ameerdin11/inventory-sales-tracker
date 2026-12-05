from pydantic import BaseModel, ConfigDict, Field

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

CategoryName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
]


class CategoryCreate(BaseModel):
    name: CategoryName
    description: str | None = None


class CategoryUpdate(BaseModel):
    name: CategoryName
    description: str | None = None


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None