from sqlalchemy import MetaData, Table, inspect, select
from sqlalchemy.orm import Session

from suppliers.models import Supplier


class SupplierHasProductsError(Exception):
    pass


def create_supplier(
    name: str,
    phone: str | None,
    email: str | None,
    address: str | None,
    user_id: int,
    db: Session,
) -> Supplier:
    supplier = Supplier(
        name=name.strip(),
        phone=phone.strip() if phone else None,
        email=email.strip().lower() if email else None,
        address=address.strip() if address else None,
        user_id=user_id,
    )
    try:
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
    except Exception:
        db.rollback()
        raise

    return supplier


def get_suppliers(user_id: int, db: Session) -> list[Supplier]:
    return (
        db.query(Supplier)
        .filter(Supplier.user_id == user_id)
        .order_by(Supplier.name, Supplier.id)
        .all()
    )


def get_supplier(supplier_id: int, user_id: int, db: Session) -> Supplier | None:
    return (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.user_id == user_id)
        .first()
    )


def update_supplier(
    supplier_id: int,
    name: str,
    phone: str | None,
    email: str | None,
    address: str | None,
    user_id: int,
    db: Session,
) -> Supplier | None:
    supplier = get_supplier(supplier_id, user_id, db)
    if supplier is None:
        return None

    supplier.name = name.strip()
    supplier.phone = phone.strip() if phone else None
    supplier.email = email.strip().lower() if email else None
    supplier.address = address.strip() if address else None

    try:
        db.commit()
        db.refresh(supplier)
    except Exception:
        db.rollback()
        raise

    return supplier


def _supplier_has_products(supplier_id: int, db: Session) -> bool:
    bind = db.get_bind()
    if not inspect(bind).has_table("products"):
        return False

    products = Table("products", MetaData(), autoload_with=bind)
    statement = (
        select(products.c.id)
        .where(products.c.supplier_id == supplier_id)
        .limit(1)
    )
    return db.execute(statement).first() is not None


def delete_supplier(supplier_id: int, user_id: int, db: Session) -> bool | None:
    supplier = get_supplier(supplier_id, user_id, db)
    if supplier is None:
        return None

    if _supplier_has_products(supplier_id, db):
        raise SupplierHasProductsError

    try:
        db.delete(supplier)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return True