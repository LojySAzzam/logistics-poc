from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):

    customer: str = Field(min_length=1, max_length=150)
    vendor: str = Field(min_length=1, max_length=150)

    pickup_location: str = Field(min_length=1, max_length=250)
    delivery_location: str = Field(min_length=1, max_length=250)

    product: str = Field(min_length=1, max_length=250)

    quantity: float = Field(gt=0)
    quantity_unit: Optional[str] = None

    packages: Optional[int] = Field(default=None, gt=0)
    manufacturing_uom: Optional[str] = None

    required_vehicle_type: Optional[str] = None

    transporter: Optional[str] = None
    driver: Optional[str] = None
    vehicle: Optional[str] = None

    requested_pickup: Optional[datetime] = None
    required_delivery: Optional[datetime] = None


class ShipmentResponse(BaseModel):
    id: int
    reference_number: str

    customer: str
    vendor: str

    pickup_location: str
    delivery_location: str

    product: str
    quantity: float
    quantity_unit: Optional[str]

    packages: Optional[int]
    manufacturing_uom: Optional[str]

    required_vehicle_type: Optional[str]

    transporter: Optional[str]
    driver: Optional[str]
    vehicle: Optional[str]

    requested_pickup: Optional[datetime]
    required_delivery: Optional[datetime]

    status: str
    delivered_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class AssignmentUpdate(BaseModel):
    transporter: str
    driver: str
    vehicle: str

class PODCreate(BaseModel):
    received_quantity: float = Field(gt=0)
    received_packages: Optional[int] = Field(default=None, gt=0)
    customer_name: str = Field(min_length=1, max_length=150)
    condition: str = Field(min_length=1, max_length=50)
    notes: Optional[str] = None

class ExceptionCreate(BaseModel):
    exception_type: str = Field(
        min_length=1,
        max_length=100
    )

    description: str = Field(
        min_length=1,
        max_length=500
    )

    severity: str = Field(
        default="MEDIUM",
        min_length=1,
        max_length=50
    )