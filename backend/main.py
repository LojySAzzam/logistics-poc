from fastapi import FastAPI, Depends, HTTPException 
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Shipment
from schemas import ShipmentCreate, ShipmentResponse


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

