from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from config.database import get_db
from products.schemas import ProductCreate, ProductResponse, ProductUpdate
from products.services import (
    DuplicateSKUError,
    ProductInUseError,
    ProductReferenceNotFoundError,
    create_product,
    delete_product,
    get_low_stock_products,
    get_product,
    get_products,
    update_product,
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ProductResponse)
def create(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_product(product, current_user.id, db)
    except ProductReferenceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except DuplicateSKUError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists",
        ) from error


@router.get("", response_model=list[ProductResponse])
def list_all(
    search: str | None = Query(default=None, min_length=1),
    category_id: int | None = Query(default=None, gt=0),
    supplier_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_products(
        current_user.id,
        db,
        search=search,
        category_id=category_id,
        supplier_id=supplier_id,
    )


@router.get("/low-stock", response_model=list[ProductResponse])
def list_low_stock(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_low_stock_products(current_user.id, db)


@router.get("/{product_id}", response_model=ProductResponse)
def get_by_id(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = get_product(product_id, current_user.id, db)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        updated = update_product(product_id, product, current_user.id, db)
    except ProductReferenceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except DuplicateSKUError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists",
        ) from error

    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return updated


@router.delete("/{product_id}")
def delete(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        deleted = delete_product(product_id, current_user.id, db)
    except ProductInUseError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a product with stock or sales history",
        ) from error

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return {"message": "Product deleted successfully"}