from pydantic import BaseModel, ConfigDict

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_id: str
    product: str
    status: str
    total: float
    expected_delivery: str
    last_updated: str
