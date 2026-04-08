"""Pydantic schemas for Product CRUD."""
from pydantic import BaseModel, Field, ConfigDict


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    available_stocks: int = Field(..., ge=0)
    price: float = Field(..., gt=0)
    tax_percentage: float = Field(..., ge=0)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    available_stocks: int | None = Field(None, ge=0)
    price: float | None = Field(None, gt=0)
    tax_percentage: float | None = Field(None, ge=0)


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int