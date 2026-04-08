"""
Purchase models.

Purchase       — one bill / invoice per customer visit.
PurchaseItem   — line items within a purchase (product + quantity + snapshot prices).
"""
import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, index=True)
    customer_email = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    # Totals stored for quick retrieval (denormalised intentionally)
    total_price_without_tax = Column(Float, nullable=False)
    total_tax = Column(Float, nullable=False)
    net_price = Column(Float, nullable=False)          # total inc tax
    rounded_net_price = Column(Float, nullable=False)  # rounded down
    cash_paid = Column(Float, nullable=False)
    balance = Column(Float, nullable=False)

    items = relationship("PurchaseItem", back_populates="purchase", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Purchase id={self.id} email={self.customer_email!r}>"


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, index=True)
    purchase_id = Column(Integer, ForeignKey("purchases.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    quantity = Column(Integer, nullable=False)

    # Snapshot of pricing at time of purchase
    unit_price = Column(Float, nullable=False)
    tax_percentage = Column(Float, nullable=False)
    purchase_price = Column(Float, nullable=False)     # unit_price * quantity (excl. tax)
    tax_for_item = Column(Float, nullable=False)       # tax amount for this line
    total_price_for_item = Column(Float, nullable=False)  # inc tax

    purchase = relationship("Purchase", back_populates="items")
    product = relationship("Product", back_populates="purchase_items")

    def __repr__(self) -> str:
        return f"<PurchaseItem purchase={self.purchase_id} product={self.product_id}>"