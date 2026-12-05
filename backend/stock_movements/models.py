from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)

from config.database import Base


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (
        CheckConstraint(
            "(movement_type = 'IN' AND quantity > 0) "
            "OR (movement_type = 'OUT' AND quantity > 0) "
            "OR (movement_type = 'ADJUST' AND quantity != 0)",
            name="ck_stock_movements_type_quantity",
        ),
        CheckConstraint("stock_after >= 0", name="ck_stock_movements_stock_after"),
    )

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    movement_type = Column(String(10), nullable=False)
    quantity = Column(Integer, nullable=False)
    stock_after = Column(Integer, nullable=False)
    note = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())