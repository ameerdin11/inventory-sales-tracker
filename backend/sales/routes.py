from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from config.database import get_db
from sales.schemas import SaleCreate, SaleResponse
from sales.services import create_sale, get_sale, get_sales
from stock_movements.services import InsufficientStockError

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SaleResponse)
def create(
    sale: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = create_sale(sale.product_id, sale.quantity, current_user.id, db)
    except InsufficientStockError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Not enough stock to complete this sale",
        ) from error

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return result


@router.get("", response_model=list[SaleResponse])
def list_all(
    product_id: int | None = Query(default=None, gt=0),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date must be earlier than or equal to end_date",
        )

    return get_sales(
        current_user.id,
        db,
        product_id=product_id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/{sale_id}", response_model=SaleResponse)
def get_by_id(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sale = get_sale(sale_id, current_user.id, db)
    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale not found",
        )
    return sale