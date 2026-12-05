from datetime import datetime

from sqlalchemy.orm import Session

from products.models import Product
from stock_movements.models import StockMovement
from stock_movements.schemas import MovementType


class ProductNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


def apply_movement_in_transaction(
    db: Session,
    product: Product,
    user_id: int,
    movement_type: MovementType,
    quantity: int,
    note: str,
) -> StockMovement:
    """Apply stock and add its history row without committing the transaction."""
    if product.user_id != user_id:
        raise ProductNotFoundError

    if movement_type == "IN":
        new_quantity = product.quantity + quantity
    elif movement_type == "OUT":
        if quantity > product.quantity:
            raise InsufficientStockError
        new_quantity = product.quantity - quantity
    else:
        new_quantity = product.quantity + quantity
        if new_quantity < 0:
            raise InsufficientStockError

    product.quantity = new_quantity
    movement = StockMovement(
        product_id=product.id,
        user_id=user_id,
        movement_type=movement_type,
        quantity=quantity,
        stock_after=new_quantity,
        note=note.strip(),
    )
    db.add(movement)
    return movement


def create_stock_movement(
    product_id: int,
    user_id: int,
    movement_type: MovementType,
    quantity: int,
    note: str,
    db: Session,
) -> StockMovement | None:
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .with_for_update()
        .first()
    )
    if product is None:
        return None

    try:
        movement = apply_movement_in_transaction(
            db,
            product,
            user_id,
            movement_type,
            quantity,
            note,
        )
        db.commit()
        db.refresh(movement)
    except Exception:
        db.rollback()
        raise

    return movement


def get_stock_movements(
    user_id: int,
    db: Session,
    product_id: int | None = None,
    movement_type: MovementType | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> list[StockMovement]:
    query = db.query(StockMovement).filter(StockMovement.user_id == user_id)
    if product_id is not None:
        query = query.filter(StockMovement.product_id == product_id)
    if movement_type is not None:
        query = query.filter(StockMovement.movement_type == movement_type)
    if start_date is not None:
        query = query.filter(StockMovement.created_at >= start_date)
    if end_date is not None:
        query = query.filter(StockMovement.created_at <= end_date)
    return query.order_by(StockMovement.created_at.desc(), StockMovement.id.desc()).all()