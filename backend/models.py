from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Float

from database import Base


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)

    reference_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    customer = Column(String(150), nullable=False)
    vendor = Column(String(150), nullable=False)

    pickup_location = Column(String(250), nullable=False)
    delivery_location = Column(String(250), nullable=False)

    product = Column(String(250), nullable=False)

    quantity = Column(Float, nullable=False)
    quantity_unit = Column(String(50), nullable=True)

    packages = Column(Integer, nullable=True)
    manufacturing_uom = Column(String(50), nullable=True)

    required_vehicle_type = Column(String(100), nullable=True)

    transporter = Column(String(150), nullable=True)
    driver = Column(String(150), nullable=True)
    vehicle = Column(String(100), nullable=True)

    requested_pickup = Column(DateTime, nullable=True)
    required_delivery = Column(DateTime, nullable=True)

    status = Column(
        String(50),
        nullable=False,
        default="CREATED"
    )

    delivered_at = Column(
    DateTime,
    nullable=True
)

    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

class POD(Base):
    __tablename__ = "pods"

    id = Column(Integer, primary_key=True, index=True)

    shipment_id = Column(
        Integer,
        nullable=False,
        index=True
    )

    received_quantity = Column(Float, nullable=False)
    received_packages = Column(Integer, nullable=True)

    customer_name = Column(String(150), nullable=False)

    condition = Column(String(50), nullable=False)

    notes = Column(String(500), nullable=True)

    confirmed_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

class ShipmentException(Base):
    __tablename__ = "shipment_exceptions"

    id = Column(Integer, primary_key=True, index=True)

    shipment_id = Column(
        Integer,
        nullable=False,
        index=True
    )

    exception_type = Column(
        String(100),
        nullable=False
    )

    description = Column(
        String(500),
        nullable=False
    )

    severity = Column(
        String(50),
        nullable=False,
        default="MEDIUM"
    )

    status = Column(
        String(50),
        nullable=False,
        default="OPEN"
    )

    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

    resolved_at = Column(
        DateTime,
        nullable=True
    )