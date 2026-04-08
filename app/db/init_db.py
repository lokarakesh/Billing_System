"""Create all tables and optionally seed demo data."""
from sqlalchemy.orm import Session

from app.db.session import Base, engine, SessionLocal
from app.models.product import Product  # noqa: F401 — registers model with Base
from app.models.purchase import Purchase, PurchaseItem  # noqa: F401


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def seed_demo_data() -> None:
    """Insert sample products if the table is empty."""
    db: Session = SessionLocal()
    try:
        if db.query(Product).count() > 0:
            return
        products = [
            Product(name="Widget A", available_stocks=100, price=49.99, tax_percentage=18.0),
            Product(name="Gadget B", available_stocks=50, price=199.00, tax_percentage=12.0),
            Product(name="Gizmo C", available_stocks=200, price=9.99, tax_percentage=5.0),
            Product(name="Doohickey D", available_stocks=75, price=349.50, tax_percentage=18.0),
            Product(name="Thingamajig E", available_stocks=30, price=79.00, tax_percentage=12.0),
        ]
        db.add_all(products)
        db.commit()
    finally:
        db.close()