import enum
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, Enum as SAEnum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TransferStatus(str, enum.Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    recipients: Mapped[list["Recipient"]] = relationship(back_populates="customer")
    transfers: Mapped[list["Transfer"]] = relationship(back_populates="customer")


class Recipient(Base):
    __tablename__ = "recipients"
    __table_args__ = (CheckConstraint("length(trim(full_name)) > 0", name="ck_recipient_name_not_blank"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(30), nullable=False)
    customer: Mapped[Customer] = relationship(back_populates="recipients")
    transfers: Mapped[list["Transfer"]] = relationship(back_populates="recipient")


class Transfer(Base):
    __tablename__ = "transfers"
    __table_args__ = (
        CheckConstraint("amount >= 10.00 AND amount <= 1000.00", name="ck_transfer_amount_range"),
        CheckConstraint("fee >= 2.00", name="ck_transfer_minimum_fee"),
        CheckConstraint("total = amount + fee", name="ck_transfer_total_matches"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    recipient_id: Mapped[int] = mapped_column(ForeignKey("recipients.id", ondelete="RESTRICT"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[TransferStatus] = mapped_column(SAEnum(TransferStatus, native_enum=False, length=10), default=TransferStatus.PENDING, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    customer: Mapped[Customer] = relationship(back_populates="transfers")
    recipient: Mapped[Recipient] = relationship(back_populates="transfers")
