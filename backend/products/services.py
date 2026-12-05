from sqlalchemy import MetaData, Table, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from categories.models import Category
from products.models import Product
from products.schemas import ProductCreate, ProductUpdate
from suppliers.models import Supplier


class ProductReferenceNotFoundError(Exception):
    pass


class DuplicateSKUError(Exception):
    pass


class ProductInUseError(Exception):
    pass


def _validate_references(
    category_id: int,
    supplier_id: int,
    user_id: int,
    db: Session,
) -> None:
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == user_id)
        .first()
    )
    if category is None:
        raise ProductReferenceNotFoundError("Category not found")

    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.user_id == user_id)
        .first()
    )
    if supplier is None:
        raise ProductReferenceNotFoundError("Supplier not found")


def _sku_exists(
    sku: str,
    user_id: int,
    db: Session,
    exclude_product_id: int | None = None,
) -> bool:
    query = db.query(Product.id).filter(
        Product.user_id == user_id,
        Product.sku == sku,
    )
    if exclude_product_id is not None:
        query = query.filter(Product.id != exclude_product_id)
    return query.first() is not None


def create_product(data: ProductCreate, user_id: int, db: Session) -> Product:
    _validate_references(data.category_id, data.supplier_id, user_id, db)
    sku = data.sku.strip().upper()
    if _sku_exists(sku, user_id, db):
        raise DuplicateSKUError

    product = Product(
        name=data.name.strip(),
        sku=sku,
        selling_price=data.selling_price,
        cost_price=data.cost_price,
        quantity=0,
        reorder_level=data.reorder_level,
        category_id=data.category_id,
        supplier_id=data.supplier_id,
        user_id=user_id,
    )
    try:
        db.add(product)
        db.commit()
        db.refresh(product)
    except IntegrityError:
        db.rollback()
        if _sku_exists(sku, user_id, db):
            raise DuplicateSKUError from None
        raise
    except Exception:
        db.rollback()
        raise

    return product


def get_products(
    user_id: int,
    db: Session,
    search: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
) -> list[Product]:
    query = db.query(Product).filter(Product.user_id == user_id)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(Product.name.ilike(term) | Product.sku.ilike(term))
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    if supplier_id is not None:
        query = query.filter(Product.supplier_id == supplier_id)
    return query.order_by(Product.name, Product.id).all()


def get_low_stock_products(user_id: int, db: Session) -> list[Product]:
    return (
        db.query(Product)
        .filter(
            Product.user_id == user_id,
            Product.quantity <= Product.reorder_level,
        )
        .order_by(Product.quantity, Product.name)
        .all()
    )


def get_product(product_id: int, user_id: int, db: Session) -> Product | None:
    return (
        db.query(Product)
        .filter(Product.id == product_id, Product.user_id == user_id)
        .first()
    )


def update_product(
    product_id: int,
    data: ProductUpdate,
    user_id: int,
    db: Session,
) -> Product | None:
    product = get_product(product_id, user_id, db)
    if product is None:
        return None

    _validate_references(data.category_id, data.supplier_id, user_id, db)
    sku = data.sku.strip().upper()
    if _sku_exists(sku, user_id, db, exclude_product_id=product_id):
        raise DuplicateSKUError

    product.name = data.name.strip()
    product.sku = sku
    product.selling_price = data.selling_price
    product.cost_price = data.cost_price
    product.reorder_level = data.reorder_level
    product.category_id = data.category_id
    product.supplier_id = data.supplier_id

    try:
        db.commit()
        db.refresh(product)
    except IntegrityError:
        db.rollback()
        if _sku_exists(sku, user_id, db, exclude_product_id=product_id):
            raise DuplicateSKUError from None
        raise
    except Exception:
        db.rollback()
        raise

    return product


def _product_has_history(product_id: int, db: Session) -> bool:
    bind = db.get_bind()
    inspector = inspect(bind)

    for table_name in ("stock_movements", "sales"):
        if not inspector.has_table(table_name):
            continue

        table = Table(table_name, MetaData(), autoload_with=bind)
        if "product_id" not in table.c:
            continue

        statement = (
            select(table.c.product_id)
            .where(table.c.product_id == product_id)
            .limit(1)
        )
        if db.execute(statement).first() is not None:
            return True

    return False


def delete_product(product_id: int, user_id: int, db: Session) -> bool | None:
    product = get_product(product_id, user_id, db)
    if product is None:
        return None

    if product.quantity > 0 or _product_has_history(product_id, db):
        raise ProductInUseError

    try:
        db.delete(product)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return True