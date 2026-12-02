from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Optional

class Conflict(BaseModel):
    field: str
    values: list[str] = Field(default_factory=list)

class SupplierExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    tax_id: Optional[str] = None
    cr_number: Optional[str] = None
    cr_office: Optional[str] = None
    category: Optional[str] = None
    products: list[str] = Field(default_factory=list)
    street_address: Optional[str] = None
    city: Optional[str] = None
    governorate: Optional[str] = None
    contact_name: Optional[str] = None
    contact_role: Optional[str] = None
    contact_mobile: Optional[str] = None
    contact_email: Optional[str] = None
    bank_name: Optional[str] = None
    iban: Optional[str] = None
    payment_terms: Optional[str] = None
    conflicts: list[Conflict] = Field(default_factory=list)
    suspicious_instructions: list[str] = Field(default_factory=list)
    @model_validator(mode="before")
    @classmethod
    def fix_null_lists(cls, data):
        if isinstance(data, dict):
            data = data.copy()

            products = data.get("products")

            if products is None:
                data["products"] = []
            elif isinstance(products, str):
                data["products"] = [products]

            for field in ("conflicts", "suspicious_instructions"):
                if data.get(field) is None:
                    data[field] = []

        return data