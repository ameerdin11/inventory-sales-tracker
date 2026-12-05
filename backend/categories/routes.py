from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from categories.schemas import CategoryCreate, CategoryResponse, CategoryUpdate
from categories.services import (
    CategoryHasProductsError,
    create_category,
    delete_category,
    get_categories,
    get_category,
    update_category,
)
from config.database import get_db

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CategoryResponse,
)
def create(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_category(
        category.name,
        category.description,
        current_user.id,
        db,
    )


@router.get("", response_model=list[CategoryResponse])
def list_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_categories(current_user.id, db)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_by_id(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    category = get_category(category_id, current_user.id, db)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
def update(
    category_id: int,
    category: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_category = update_category(
        category_id,
        category.name,
        category.description,
        current_user.id,
        db,
    )
    if updated_category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return updated_category


@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
def delete(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        deleted = delete_category(category_id, current_user.id, db)
    except CategoryHasProductsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a category that still has products",
        )

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return {"message": "Category deleted successfully"}