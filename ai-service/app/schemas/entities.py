from typing import Optional
from datetime import date
from pydantic import BaseModel, Field


class RecordPurchaseEntities(BaseModel):
    """Entity schema for record_purchase intent (add product to inventory)"""
    product_name: str = Field(..., description="Name of the product")
    quantity: int = Field(..., gt=0, description="Quantity purchased")
    unit_price: float = Field(..., gt=0, description="Price per unit")
    supplier: Optional[str] = Field(None, description="Name of the supplier")
    purchase_date: Optional[date] = Field(None, description="Date of purchase")
    expiry_date: Optional[date] = Field(None, description="Product expiry date")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "product_name": "Maggi",
                "quantity": 20,
                "unit_price": 12,
                "supplier": "ABC Traders",
                "purchase_date": "2026-07-04",
                "expiry_date": None
            }
        }
    }


class CompleteSaleEntities(BaseModel):
    """Entity schema for complete_sale intent (sell product from inventory)"""
    product_name: str = Field(..., description="Name of the product being sold")
    quantity: int = Field(..., gt=0, description="Quantity sold")
    unit_price: Optional[float] = Field(None, gt=0, description="Selling price per unit")
    customer: Optional[str] = Field(None, description="Name of the customer")
    sale_date: Optional[date] = Field(None, description="Date of sale")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "product_name": "Maggi",
                "quantity": 5,
                "unit_price": 15,
                "customer": "John Retail Store",
                "sale_date": "2026-07-05"
            }
        }
    }
