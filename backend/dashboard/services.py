from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from products.models import Product
from sales.models import Sale


def get_dashboard_data(user_id: int, db: Session) -> dict:
    revenue_expression = func.coalesce(func.sum(Sale.total_amount), 0)
    profit_expression = func.coalesce(
        func.sum((Sale.unit_price - Sale.unit_cost) * Sale.quantity),
        0,
    )
    totals = (
        db.query(
            revenue_expression,
            profit_expression,
            func.count(Sale.id),
        )
        .filter(Sale.user_id == user_id)
        .one()
    )

    low_stock_count = (
        db.query(func.count(Product.id))
        .filter(
            Product.user_id == user_id,
            Product.quantity <= Product.reorder_level,
        )
        .scalar()
    )

    day_expression = func.date(Sale.created_at)
    daily_rows = (
        db.query(
            day_expression.label("sale_date"),
            func.count(Sale.id).label("sales_count"),
            func.sum(Sale.total_amount).label("revenue"),
        )
        .filter(Sale.user_id == user_id)
        .group_by(day_expression)
        .order_by(day_expression)
        .all()
    )

    top_rows = (
        db.query(
            Product.id.label("product_id"),
            Product.name,
            Product.sku,
            func.sum(Sale.quantity).label("quantity_sold"),
            func.sum(Sale.total_amount).label("revenue"),
        )
        .join(Sale, Sale.product_id == Product.id)
        .filter(
            Sale.user_id == user_id,
            Product.user_id == user_id,
        )
        .group_by(Product.id, Product.name, Product.sku)
        .order_by(
            func.sum(Sale.quantity).desc(),
            func.sum(Sale.total_amount).desc(),
            Product.name,
        )
        .limit(5)
        .all()
    )

    return {
        "summary": {
            "total_revenue": Decimal(str(totals[0] or 0)),
            "total_profit": Decimal(str(totals[1] or 0)),
            "number_of_sales": totals[2],
            "low_stock_products": low_stock_count or 0,
        },
        "sales_over_time": [
            {
                "date": (
                    row.sale_date
                    if isinstance(row.sale_date, date)
                    else date.fromisoformat(row.sale_date)
                ),
                "sales_count": row.sales_count,
                "revenue": Decimal(str(row.revenue or 0)),
            }
            for row in daily_rows
        ],
        "top_selling_products": [
            {
                "product_id": row.product_id,
                "name": row.name,
                "sku": row.sku,
                "quantity_sold": row.quantity_sold,
                "revenue": Decimal(str(row.revenue or 0)),
            }
            for row in top_rows
        ],
    }