from fastapi import FastAPI, Depends, HTTPException
from datetime import datetime, timezone 
from pydantic import BaseModel 
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Shipment, POD, ShipmentException
from schemas import (
    ShipmentCreate,
    ShipmentResponse,
    AssignmentUpdate,
    PODCreate,
    ExceptionCreate
)
class StatusUpdate(BaseModel):
    status: str

# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Logistics Management POC",
    description="Proof of concept for shipment management and delivery tracking",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Logistics Management POC is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/shipments", response_model=ShipmentResponse)
def create_shipment(
    shipment: ShipmentCreate,
    db: Session = Depends(get_db)
):
    new_shipment = Shipment(
        reference_number=shipment.reference_number,
        customer=shipment.customer,
        vendor=shipment.vendor,
        pickup_location=shipment.pickup_location,
        delivery_location=shipment.delivery_location,
        product=shipment.product,
        quantity=shipment.quantity,
        quantity_unit=shipment.quantity_unit,
        packages=shipment.packages,
        required_vehicle_type=shipment.required_vehicle_type,
        transporter=shipment.transporter,
        driver=shipment.driver,
        vehicle=shipment.vehicle,
        requested_pickup=shipment.requested_pickup,
        required_delivery=shipment.required_delivery,
    )

    db.add(new_shipment)
    db.commit()
    db.refresh(new_shipment)

    return new_shipment

@app.get("/shipments", response_model=list[ShipmentResponse])
def get_shipments(db: Session = Depends(get_db)):
    shipments = db.query(Shipment).all()

    return shipments

@app.get("/shipments/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(
    shipment_id: int,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    return shipment

@app.patch("/shipments/{shipment_id}/status", response_model=ShipmentResponse)
def update_shipment_status(
    shipment_id: int,
    status_update: StatusUpdate,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    shipment.status = status_update.status.upper()

    db.commit()
    db.refresh(shipment)

    return shipment

@app.patch("/shipments/{shipment_id}/assignment", response_model=ShipmentResponse)
def assign_shipment(
    shipment_id: int,
    assignment: AssignmentUpdate,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    shipment.transporter = assignment.transporter
    shipment.driver = assignment.driver
    shipment.vehicle = assignment.vehicle
    shipment.status = "ASSIGNED"

    db.commit()
    db.refresh(shipment)

    return shipment

@app.patch("/shipments/{shipment_id}/pickup", response_model=ShipmentResponse)
def pickup_shipment(
    shipment_id: int,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.status != "ASSIGNED":
        raise HTTPException(
            status_code=400,
            detail="Shipment must be ASSIGNED before pickup"
        )

    shipment.status = "PICKED_UP"

    db.commit()
    db.refresh(shipment)

    return shipment

@app.patch("/shipments/{shipment_id}/transit", response_model=ShipmentResponse)
def start_transit(
    shipment_id: int,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.status != "PICKED_UP":
        raise HTTPException(
            status_code=400,
            detail="Shipment must be PICKED_UP before starting transit"
        )

    shipment.status = "IN_TRANSIT"

    db.commit()
    db.refresh(shipment)

    return shipment

@app.patch("/shipments/{shipment_id}/delivery", response_model=ShipmentResponse)
def deliver_shipment(
    shipment_id: int,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.status != "IN_TRANSIT":
        raise HTTPException(
            status_code=400,
            detail="Shipment must be IN_TRANSIT before delivery"
        )

    shipment.status = "DELIVERED"
    shipment.delivered_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(shipment)

    return shipment

@app.post("/shipments/{shipment_id}/pod")
def create_pod(
    shipment_id: int,
    pod: PODCreate,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.status != "DELIVERED":
        raise HTTPException(
            status_code=400,
            detail="Shipment must be DELIVERED before creating POD"
        )

    new_pod = POD(
        shipment_id=shipment.id,
        received_quantity=pod.received_quantity,
        received_packages=pod.received_packages,
        customer_name=pod.customer_name,
        condition=pod.condition,
        notes=pod.notes
    )

    db.add(new_pod)

    shipment.status = "CUSTOMER_CONFIRMED"

    db.commit()
    db.refresh(new_pod)

    return {
        "message": "POD created successfully",
        "pod_id": new_pod.id,
        "shipment_id": shipment.id,
        "shipment_status": shipment.status,
        "customer_name": new_pod.customer_name,
        "received_quantity": new_pod.received_quantity,
        "received_packages": new_pod.received_packages,
        "condition": new_pod.condition,
        "notes": new_pod.notes,
        "confirmed_at": new_pod.confirmed_at
    }

@app.post("/shipments/{shipment_id}/exceptions")
def create_exception(
    shipment_id: int,
    exception: ExceptionCreate,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    new_exception = ShipmentException(
        shipment_id=shipment.id,
        exception_type=exception.exception_type,
        description=exception.description,
        severity=exception.severity.upper(),
        status="OPEN"
    )

    db.add(new_exception)

    shipment.status = "EXCEPTION"

    db.commit()
    db.refresh(new_exception)

    return {
        "message": "Exception created successfully",
        "exception_id": new_exception.id,
        "shipment_id": shipment.id,
        "shipment_status": shipment.status,
        "exception_type": new_exception.exception_type,
        "description": new_exception.description,
        "severity": new_exception.severity,
        "status": new_exception.status,
        "created_at": new_exception.created_at
    }

@app.patch("/shipments/{shipment_id}/exceptions/{exception_id}/resolve")
def resolve_exception(
    shipment_id: int,
    exception_id: int,
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    exception = db.query(ShipmentException).filter(
        ShipmentException.id == exception_id,
        ShipmentException.shipment_id == shipment_id
    ).first()

    if exception is None:
        raise HTTPException(
            status_code=404,
            detail="Exception not found"
        )

    if exception.status == "RESOLVED":
        raise HTTPException(
            status_code=400,
            detail="Exception is already resolved"
        )

    exception.status = "RESOLVED"
    exception.resolved_at = datetime.now(timezone.utc)

    # Return shipment to its previous completed state
    shipment.status = "CUSTOMER_CONFIRMED"

    db.commit()
    db.refresh(exception)

    return {
        "message": "Exception resolved successfully",
        "exception_id": exception.id,
        "shipment_id": shipment.id,
        "shipment_status": shipment.status,
        "exception_type": exception.exception_type,
        "severity": exception.severity,
        "status": exception.status,
        "resolved_at": exception.resolved_at
    }