from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

CUSTOMER_CODES = {
    "Cairo Distribution Center": "CDC",
    "Alexandria Distribution Center": "ADC",
    "Giza Distribution Center": "GDC",
    "Mansoura Distribution Center": "MDC",
}


VENDOR_CODES = {
    "Nile Manufacturing": "NM",
    "Delta Industries": "DI",
    "Egyptian Packaging Co.": "EPC",
}


PRODUCT_CODES = {
    "Industrial Materials": "IND",
    "Raw Materials": "RAW",
    "Chemical Materials": "CHEM",

    "Steel Components": "STL",
    "Machine Parts": "MCH",
    "Metal Products": "MET",

    "Packaging Materials": "PKG",
    "Cartons": "CAR",
    "Plastic Containers": "PLC",
}

def generate_reference_number(
    customer: str,
    product: str,
    vendor: str,
    db: Session
):
    today = datetime.now(timezone.utc)

    date_code = today.strftime("%Y%m%d")

    customer_code = CUSTOMER_CODES.get(customer)
    product_code = PRODUCT_CODES.get(product)
    vendor_code = VENDOR_CODES.get(vendor)

    if not customer_code:
        raise HTTPException(
            status_code=400,
            detail="Invalid customer"
        )

    if not product_code:
        raise HTTPException(
            status_code=400,
            detail="Invalid product"
        )

    if not vendor_code:
        raise HTTPException(
            status_code=400,
            detail="Invalid vendor"
        )

    prefix = (
        f"{date_code}-"
        f"{customer_code}-"
        f"{product_code}-"
        f"{vendor_code}-"
    )

    todays_shipments = (
        db.query(Shipment)
        .filter(
            Shipment.reference_number.like(
                f"{date_code}-%"
            )
        )
        .count()
    )

    sequence = todays_shipments + 1

    reference_number = (
        f"{prefix}{sequence:03d}"
    )

    return reference_number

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


@app.post(
    "/shipments",
    response_model=ShipmentResponse
)
def create_shipment(
    shipment: ShipmentCreate,
    db: Session = Depends(get_db)
):

    reference_number = generate_reference_number(
        customer=shipment.customer,
        product=shipment.product,
        vendor=shipment.vendor,
        db=db
    )

    new_shipment = Shipment(

        reference_number=reference_number,

        customer=shipment.customer,
        vendor=shipment.vendor,

        pickup_location=shipment.pickup_location,
        delivery_location=shipment.delivery_location,

        product=shipment.product,

        quantity=shipment.quantity,
        quantity_unit=shipment.quantity_unit,

        packages=shipment.packages,
        manufacturing_uom=shipment.manufacturing_uom,

        required_vehicle_type=
            shipment.required_vehicle_type,

        transporter=shipment.transporter,
        driver=shipment.driver,
        vehicle=shipment.vehicle,

        requested_pickup=
            shipment.requested_pickup,

        required_delivery=
            shipment.required_delivery,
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

@app.patch(
    "/shipments/{shipment_id}",
    response_model=ShipmentResponse
)
def update_shipment(
    shipment_id: int,
    update: ShipmentCreate,
    db: Session = Depends(get_db)
):

    shipment = (
        db.query(Shipment)
        .filter(Shipment.id == shipment_id)
        .first()
    )

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    # Request can only be edited before assignment
    if shipment.status != "CREATED":
        raise HTTPException(
            status_code=400,
            detail="Only CREATED shipments can be edited"
        )

    shipment.customer = update.customer
    shipment.vendor = update.vendor
    shipment.product = update.product

    shipment.quantity = update.quantity
    shipment.quantity_unit = update.quantity_unit

    shipment.packages = update.packages
    shipment.manufacturing_uom = update.manufacturing_uom

    shipment.pickup_location = update.pickup_location
    shipment.delivery_location = update.delivery_location

    shipment.requested_pickup = update.requested_pickup
    shipment.required_delivery = update.required_delivery

    shipment.required_vehicle_type = (
        update.required_vehicle_type
    )

    db.commit()
    db.refresh(shipment)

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
    shipment = (
        db.query(Shipment)
        .filter(Shipment.id == shipment_id)
        .first()
    )

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    exception = (
        db.query(ShipmentException)
        .filter(
            ShipmentException.id == exception_id,
            ShipmentException.shipment_id == shipment_id
        )
        .first()
    )

    if exception is None:
        raise HTTPException(
            status_code=404,
            detail="Issue not found"
        )

    # Only block an issue that has actually been resolved
    if exception.status == "RESOLVED":
        raise HTTPException(
            status_code=400,
            detail="Issue has already been processed"
        )

    exception.status = "RESOLVED"
    exception.resolved_at = datetime.now(timezone.utc)

    shipment.status = "CUSTOMER_CONFIRMED"

    db.commit()

    db.refresh(exception)
    db.refresh(shipment)

    return {
        "message": "Issue resolved successfully",
        "exception_id": exception.id,
        "shipment_id": shipment.id,
        "shipment_status": shipment.status,
        "status": exception.status,
        "resolved_at": exception.resolved_at
    }

@app.patch(
    "/shipments/{shipment_id}/exceptions/{exception_id}/reject"
)
def reject_exception(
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
            detail="Issue has already been processed"
        )

    exception.status = "RESOLVED"
    exception.resolved_at = datetime.now(timezone.utc)

    shipment.status = "REJECTED_RETURN"

    db.commit()
    db.refresh(exception)
    db.refresh(shipment)

    return {
        "message": "Delivery rejected and shipment marked for return",
        "exception_id": exception.id,
        "shipment_id": shipment.id,
        "shipment_status": shipment.status,
        "status": exception.status,
        "resolved_at": exception.resolved_at
    }

@app.get("/exceptions")
def get_exceptions(
    db: Session = Depends(get_db)
):
    exceptions = (
        db.query(ShipmentException)
        .order_by(ShipmentException.created_at.desc())
        .all()
    )

    results = []

    for exception in exceptions:

        shipment = db.query(Shipment).filter(
            Shipment.id == exception.shipment_id
        ).first()

        results.append({
            "id": exception.id,
            "shipment_id": exception.shipment_id,
            "reference_number": (
                shipment.reference_number
                if shipment
                else "Unknown"
            ),
            "customer": (
                shipment.customer
                if shipment
                else "Unknown"
            ),
            "exception_type": exception.exception_type,
            "description": exception.description,
            "severity": exception.severity,
            "status": exception.status,
            "shipment_status": shipment.status if shipment else "UNKNOWN",
            "created_at": exception.created_at,
            "resolved_at": exception.resolved_at
        })

    return results

@app.get("/performance")
def get_performance(
    db: Session = Depends(get_db)
):
    shipments = db.query(Shipment).all()

    total_shipments = len(shipments)

    delivered_shipments = [
        shipment for shipment in shipments
        if shipment.delivered_at is not None
    ]

    eligible_shipments = []

    for shipment in delivered_shipments:

        # OTIF requires both a delivery deadline and a POD
        if shipment.required_delivery is None:
            continue

        pod = db.query(POD).filter(
            POD.shipment_id == shipment.id
        ).first()

        if pod is None:
            continue

        eligible_shipments.append(
            (shipment, pod)
        )

    on_time_count = 0
    in_full_count = 0
    otif_count = 0

    for shipment, pod in eligible_shipments:

        # On Time
        on_time = (
            shipment.delivered_at
            <= shipment.required_delivery
        )

        # In Full
        in_full = (
            pod.received_quantity
            >= shipment.quantity
        )

        if on_time:
            on_time_count += 1

        if in_full:
            in_full_count += 1

        if on_time and in_full:
            otif_count += 1

    eligible_count = len(eligible_shipments)

    if eligible_count > 0:
        on_time_percentage = (
            on_time_count / eligible_count
        ) * 100

        in_full_percentage = (
            in_full_count / eligible_count
        ) * 100

        otif_percentage = (
            otif_count / eligible_count
        ) * 100
    else:
        on_time_percentage = 0
        in_full_percentage = 0
        otif_percentage = 0

    return {
        "total_shipments": total_shipments,
        "delivered_shipments": len(delivered_shipments),
        "otif_eligible_shipments": eligible_count,
        "on_time_shipments": on_time_count,
        "in_full_shipments": in_full_count,
        "otif_shipments": otif_count,
        "on_time_percentage": round(on_time_percentage, 2),
        "in_full_percentage": round(in_full_percentage, 2),
        "otif_percentage": round(otif_percentage, 2)
    }