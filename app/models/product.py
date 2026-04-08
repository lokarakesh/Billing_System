"""Product model — represents items available in the shop."""
from sqlalchemy import Column, Integer, String, Float, CheckConstraint
from sqlalchemy.orm import relationship

from app.db.session import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    available_stocks = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False)
    tax_percentage = Column(Float, nullable=False, default=0.0)

    purchase_items = relationship("PurchaseItem", back_populates="product")

    __table_args__ = (
        CheckConstraint("available_stocks >= 0", name="ck_product_stock_non_negative"),
        CheckConstraint("price > 0", name="ck_product_price_positive"),
        CheckConstraint("tax_percentage >= 0", name="ck_product_tax_non_negative"),
    )

    def __repr__(self) -> str:
        return f"<Product id={self.id} name={self.name!r}>"