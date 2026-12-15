from database import Base 
from datetime import datetime 
from sqlalchemy import ForeignKey, func, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Payment(Base): 
    __tablename__ = "payment"

    payment_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    paid_by: Mapped[int] = mapped_column(ForeignKey("user.user_id", ondelete="CASCADE"))
    trip_id: Mapped[int] = mapped_column(ForeignKey("trip.trip_id", ondelete="CASCADE"))
    created_by: Mapped[int] = mapped_column(ForeignKey("user.user_id", ondelete="CASCADE"))
    amount: Mapped[int] = mapped_column(Integer)  # En centimos
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    createdAt: Mapped[datetime] = mapped_column(server_default=func.now())


    payment_user: Mapped["User"] = relationship(back_populates="payment_user", foreign_keys=[paid_by])
    payment_creator: Mapped["User"] = relationship(back_populates="payment_creator", foreign_keys=[created_by])

    payment_trip: Mapped["Trip"] = relationship(back_populates="payment_trip")

    splits: Mapped[list["PaymentSplit"]] = relationship(
        back_populates="payment", 
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f""""Payment(payment_id={self.payment_id}, paid_by={self.paid_by}, trip_id={self.trip_id}, 
        created_by={self.created_by}, amount={self.amount}, name={self.name}, description={self.description})"""