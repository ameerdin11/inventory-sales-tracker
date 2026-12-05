from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from config.database import get_db
from suppliers.schemas import SupplierCreate, SupplierResponse, SupplierUpdate
from suppliers.services import (
    SupplierHasProductsError,
    create_supplier,
    delete_supplier,
    get_supplier,
    get_suppliers,
    update_supplier,
)

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SupplierResponse)
def create(
    supplier: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_supplier(
        supplier.name,
        supplier.phone,
        supplier.email,
        supplier.address,
        current_user.id,
        db,
    )


@router.get("", response_model=list[SupplierResponse])
def list_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_suppliers(current_user.id, db)


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_by_id(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    supplier = get_supplier(supplier_id, current_user.id, db)
    if supplier is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Supplier not found",
        )
    return supplier


@router.put("/{supplier_id}", response_model=SupplierResponse)
def update(
    supplier_id: int,
    supplier: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_supplier = update_supplier(
        supplier_id,
        supplier.name,
        supplier.phone,
        supplier.email,
        supplier.address,
        current_user.id,
        db,
    )
    if updated_supplier is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Supplier not found",
        )
    return updated_supplier


@router.delete("/{supplier_id}")
def delete(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        deleted = delete_supplier(supplier_id, current_user.id, db)
    except SupplierHasProductsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a supplier that still has products",
        ) from error

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Supplier not found",
        )
    return {"message": "Supplier deleted successfully"}