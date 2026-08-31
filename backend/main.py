from fastapi import FastAPI

from database import Base, engine
import models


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