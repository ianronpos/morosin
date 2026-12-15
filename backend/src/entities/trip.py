from datetime import datetime
from sqlalchemy import ForeignKey, func, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base



class Trip(Base):
    __tablename__ = "trip"

    trip_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    trip_name: Mapped[str] = mapped_column(String(255))
    creator_id: Mapped[int] = mapped_column(ForeignKey("user.user_id", ondelete="CASCADE"))
    currency: Mapped[str] = mapped_column(String(10), default='EUR')
    start_date: Mapped[datetime] = mapped_column(server_default=None, nullable=True)
    end_date: Mapped[datetime] = mapped_column(server_default=None, nullable=True)
    createdAt: Mapped[datetime] = mapped_column(server_default=func.now())

    creator: Mapped["User"] = relationship(back_populates="trip")

    trip: Mapped[list["TripMember"]] = relationship(back_populates="trips")

    payment_trip: Mapped[list["Payment"]] = relationship(back_populates="payment_trip")

    def __repr__(self):
        return (f"Trip(trip_id={self.trip_id}, tripName={self.trip_name}, creatorId={self.creator_id}, "
                f"currency={self.currency}, startDate={self.start_date}, endDate={self.end_date})"
        )
