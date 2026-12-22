from datetime import datetime
from sqlalchemy import func, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class User(Base): 
    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_name: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password: Mapped[str] = mapped_column(String(255))
    createdAt: Mapped[datetime] = mapped_column(server_default=func.now())

    created_trips: Mapped[list["Trip"]] = relationship(back_populates="creator")

    memberships: Mapped[list["TripMember"]] = relationship(back_populates="user")

    paid_payments: Mapped[list["Payment"]] = relationship(back_populates="payer", foreign_keys="Payment.paid_by")
    created_payments: Mapped[list["Payment"]] = relationship(back_populates="creator", foreign_keys="Payment.created_by")

    # passive_deletes="all": el ORM no toca los splits, la BD aplica el RESTRICT
    payment_splits: Mapped[list["PaymentSplit"]] = relationship(
        back_populates="user",
        passive_deletes="all"
    )

    def __repr__(self) -> str:
        return f"User(userId={self.user_id}, userName={self.user_name}, email={self.email})"