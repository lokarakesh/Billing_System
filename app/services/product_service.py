"""
Product service — all business logic for product management.
Follows Single Responsibility and DRY principles.
"""
from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    """Encapsulates all product-related DB operations."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[Product]:
        return self._db.query(Product).order_by(Product.id).all()

    def get_by_id(self, product_id: int) -> Product | None:
        return self._db.query(Product).filter(Product.id == product_id).first()

    def create(self, payload: ProductCreate) -> Product:
        product = Product(**payload.model_dump())
        self._db.add(product)
        self._db.commit()
        self._db.refresh(product)
        return product

    def update(self, product_id: int, payload: ProductUpdate) -> Product | None:
        product = self.get_by_id(product_id)
        if not product:
            return None
        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(product, field, value)
        self._db.commit()
        self._db.refresh(product)
        return product

    def delete(self, product_id: int) -> bool:
        product = self.get_by_id(product_id)
        if not product:
            return False
        self._db.delete(product)
        self._db.commit()
        return True