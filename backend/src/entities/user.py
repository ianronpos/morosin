from datetime import datetime
from sqlalchemy import ForeignKey, func, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class User(Base): 
    __tablename__ = "user"

    user_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_name: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password: Mapped[str] = mapped_column(String(255))
    createdAt: Mapped[datetime] = mapped_column(server_default=func.now())

    trip: Mapped["Trip"] = relationship(back_populates="creator")

    trip_member: Mapped["TripMember"] = relationship(back_populates="member")

    payment_user: Mapped["Payment"] = relationship(back_populates="payment_user", foreign_keys="Payment.paid_by")
    payment_creator: Mapped["Payment"] = relationship(back_populates=  "payment_creator", foreign_keys="Payment.created_by")

    payment_split: Mapped["PaymentSplit"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan", 
        passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"User(userId={self.userId}, userName={self.userName}, email={self.email}, password={self.password})"