from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from products.models import Product
from sales.models import Sale
from stock_movements.services import (
    InsufficientStockError,
    ProductNotFoundError,
    apply_movement_in_transaction,
)


def create_sale(
    product_id: int,
    quantity: int,
    user_id: int,
    db: Session,
) -> Sale | None:
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .with_for_update()
        .first()
    )
    if product is None:
        return None

    unit_price = Decimal(product.selling_price)
    unit_cost = Decimal(product.cost_price)
    sale = Sale(
        product_id=product.id,
        user_id=user_id,
        quantity=quantity,
        unit_price=unit_price,
        unit_cost=unit_cost,
        total_amount=unit_price * quantity,
    )

    try:
        apply_movement_in_transaction(
            db,
            product,
            user_id,
            "OUT",
            quantity,
            "Sale",
        )
        db.add(sale)
        db.commit()
        db.refresh(sale)
    except Exception:
        db.rollback()
        raise

    return sale


def get_sales(
    user_id: int,
    db: Session,
    product_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> list[Sale]:
    query = db.query(Sale).filter(Sale.user_id == user_id)
    if product_id is not None:
        query = query.filter(Sale.product_id == product_id)
    if start_date is not None:
        query = query.filter(Sale.created_at >= start_date)
    if end_date is not None:
        query = query.filter(Sale.created_at <= end_date)
    return query.order_by(Sale.created_at.desc(), Sale.id.desc()).all()


def get_sale(sale_id: int, user_id: int, db: Session) -> Sale | None:
    return (
        db.query(Sale)
        .filter(Sale.id == sale_id, Sale.user_id == user_id)
        .first()
    )