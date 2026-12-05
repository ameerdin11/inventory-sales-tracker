from sqlalchemy import MetaData, Table, inspect, select
from sqlalchemy.orm import Session

from categories.models import Category


class CategoryHasProductsError(Exception):
    pass


def create_category(
    name: str,
    description: str | None,
    user_id: int,
    db: Session,
) -> Category:
    category = Category(
        name=name.strip(),
        description=description.strip() if description else None,
        user_id=user_id,
    )
    try:
        db.add(category)
        db.commit()
        db.refresh(category)
    except Exception:
        db.rollback()
        raise

    return category


def get_categories(user_id: int, db: Session) -> list[Category]:
    return (
        db.query(Category)
        .filter(Category.user_id == user_id)
        .order_by(Category.name, Category.id)
        .all()
    )


def get_category(category_id: int, user_id: int, db: Session) -> Category | None:
    return (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == user_id)
        .first()
    )


def update_category(
    category_id: int,
    name: str,
    description: str | None,
    user_id: int,
    db: Session,
) -> Category | None:
    category = get_category(category_id, user_id, db)
    if category is None:
        return None

    category.name = name.strip()
    category.description = description.strip() if description else None

    try:
        db.commit()
        db.refresh(category)
    except Exception:
        db.rollback()
        raise

    return category


def _category_has_products(category_id: int, db: Session) -> bool:
    bind = db.get_bind()
    if not inspect(bind).has_table("products"):
        return False

    products = Table("products", MetaData(), autoload_with=bind)
    statement = (
        select(products.c.id)
        .where(products.c.category_id == category_id)
        .limit(1)
    )
    return db.execute(statement).first() is not None


def delete_category(category_id: int, user_id: int, db: Session) -> bool | None:
    category = get_category(category_id, user_id, db)
    if category is None:
        return None

    if _category_has_products(category_id, db):
        raise CategoryHasProductsError

    try:
        db.delete(category)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return True