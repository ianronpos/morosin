from database import Base 
from datetime import datetime 
from sqlalchemy import func, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

# PaymentSplit relacion N:M entre payments:user 
class PaymentSplit(Base): 
    __tablename__ = "payment_split"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.user_id", ondelete="CASCADE"), 
        primary_key=True,
        autoincrement=False 
    )

    payment_id: Mapped[int] = mapped_column(
        ForeignKey("payment.payment_id", ondelete="CASCADE"), 
        primary_key=True,
        autoincrement=False
    )

    createdAt: Mapped[datetime] = mapped_column(
        server_default=func.now()
    )

    user: Mapped["User"] = relationship()
    payment: Mapped[list["Payment"]] = relationship(
        back_populates="splits"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "payment_id", name="unique_payment_user"),
    )
