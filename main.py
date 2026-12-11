from datetime import datetime, timedelta, timezone
from decimal import Decimal
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import Customer, Recipient, Transfer, TransferStatus
from app.schemas import TransferCreate, TransferOut
from app.services import calculate_fee


def create_app() -> FastAPI:
    settings = get_settings()
    api = FastAPI(title=settings.app_name, version="1.0.0", description="A small, validated USD transfers service.")

    @api.get("/health")
    def health(db: Session = Depends(get_db)):
        try:
            db.execute(text("SELECT 1"))
            return {"status": "ok"}
        except SQLAlchemyError:
            raise HTTPException(status_code=503, detail="Database is unavailable.")

    @api.post("/transfers", response_model=TransferOut, status_code=status.HTTP_201_CREATED)
    def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
        customer = db.get(Customer, payload.customerId)
        if customer is None:
            raise HTTPException(status_code=400, detail="Customer does not exist.")
        recipient = db.get(Recipient, payload.recipientId)
        if recipient is None or recipient.customer_id != customer.id:
            raise HTTPException(status_code=400, detail="Recipient does not belong to this customer.")
        try:
            fee = calculate_fee(payload.amount)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        transfer = Transfer(
            customer_id=customer.id,
            recipient_id=recipient.id,
            amount=payload.amount,
            fee=fee,
            total=(payload.amount + fee).quantize(Decimal("0.01")),
            status=TransferStatus.PENDING,
        )
        db.add(transfer)
        try:
            db.commit()
            db.refresh(transfer)
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(status_code=500, detail="Could not save transfer.")
        return transfer

    @api.get("/transfers/{transfer_id}", response_model=TransferOut)
    def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
        transfer = db.get(Transfer, transfer_id)
        if transfer is None:
            raise HTTPException(status_code=404, detail="Transfer not found.")
        return transfer

    @api.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
    def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
        transfer = db.get(Transfer, transfer_id)
        if transfer is None:
            raise HTTPException(status_code=404, detail="Transfer not found.")
        if transfer.status != TransferStatus.PENDING:
            raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled.")
        transfer.status = TransferStatus.CANCELLED
        db.commit()
        db.refresh(transfer)
        return transfer

    @api.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
    def list_customer_transfers(
        customer_id: int,
        status_filter: TransferStatus | None = Query(default=None, alias="status"),
        db: Session = Depends(get_db),
    ):
        if db.get(Customer, customer_id) is None:
            raise HTTPException(status_code=404, detail="Customer not found.")
        statement = select(Transfer).where(Transfer.customer_id == customer_id)
        if status_filter is not None:
            statement = statement.where(Transfer.status == status_filter)
        statement = statement.order_by(Transfer.created_at.desc(), Transfer.id.desc())
        return list(db.scalars(statement).all())

    return api


app = create_app()
