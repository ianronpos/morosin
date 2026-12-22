from database import Base
from datetime import datetime
from sqlalchemy import func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

# PaymentSplit: relacion N:M entre payment y user.
# Indica que usuarios participan en un pago; el importe se reparte a partes iguales.
class PaymentSplit(Base):
    __tablename__ = "payment_split"

    payment_id: Mapped[int] = mapped_column(
        ForeignKey("payment.payment_id", ondelete="CASCADE"),
        primary_key=True,
        autoincrement=False
    )

    # RESTRICT: no se puede borrar un usuario que participa en pagos, cambiaria los balances
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.user_id", ondelete="RESTRICT"),
        primary_key=True,
        autoincrement=False
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now()
    )

    payment: Mapped["Payment"] = relationship(back_populates="splits")
    user: Mapped["User"] = relationship(back_populates="payment_splits")

    def __repr__(self):
        return f"PaymentSplit(payment_id={self.payment_id}, user_id={self.user_id})"
