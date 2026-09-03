# LogiFlow - Logistics Management POC

LogiFlow is a proof-of-concept logistics management system designed to demonstrate an end-to-end shipment workflow from creation through delivery confirmation and performance tracking.

## Core Workflow

The current POC supports the following shipment lifecycle:

1. Create Shipment
2. Assign Transporter / Driver / Vehicle
3. Confirm Pickup
4. Start Transit
5. Mark as Delivered
6. Create Proof of Delivery (POD)
7. Confirm Customer Receipt
8. Report and Resolve Shipment Exceptions
9. Track OTIF Performance

## Features

### Shipment Management
- Create new shipments
- View all shipments
- Search shipments
- View shipment details
- Track shipment status

### Transport Operations
- Assign transporter
- Assign driver
- Assign vehicle
- Confirm pickup
- Move shipment to in-transit status
- Confirm delivery

### Proof of Delivery
- Record received quantity
- Record received packages
- Record customer name
- Record delivery condition
- Add delivery notes
- Confirm customer receipt

### Exception Management
- Report shipment exceptions
- Select exception type
- Set severity
- Add description
- View all exceptions
- Resolve open exceptions

### Performance Tracking
- Total shipments
- Delivered shipments
- OTIF-eligible shipments
- On-time percentage
- In-full percentage
- OTIF percentage

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Uvicorn

### Frontend
- HTML
- CSS
- JavaScript

## Architecture

```text
Frontend
HTML / CSS / JavaScript
        │
        │ REST API
        ▼
FastAPI Backend
        │
        ▼
SQLAlchemy ORM
        │
        ▼
SQLite Database