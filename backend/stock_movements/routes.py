from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from config.database import get_db
from stock_movements.schemas import (
    MovementType,
    StockMovementCreate,
    StockMovementResponse,
)
from stock_movements.services import (
    InsufficientStockError,
    ProductNotFoundError,
    create_stock_movement,
    get_stock_movements,
)

router = APIRouter(prefix="/stock-movements", tags=["Stock Movements"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=StockMovementResponse,
)
def create(
    movement: StockMovementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = create_stock_movement(
            movement.product_id,
            current_user.id,
            movement.movement_type,
            movement.quantity,
            movement.note,
            db,
        )
    except InsufficientStockError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The movement would reduce stock below zero",
        ) from error
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from error

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return result


@router.get("", response_model=list[StockMovementResponse])
def list_all(
    product_id: int | None = Query(default=None, gt=0),
    movement_type: MovementType | None = None,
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

    return get_stock_movements(
        current_user.id,
        db,
        product_id=product_id,
        movement_type=movement_type,
        start_date=start_date,
        end_date=end_date,
    )