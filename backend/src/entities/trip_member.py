from sqlalchemy.orm import Mapped, relationship, mapped_column 
from sqlalchemy import ForeignKey, func, UniqueConstraint
from datetime import datetime
from database import Base

class TripMember(Base): 
    __tablename__ = "trip_member"

    trip_member_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.user_id", ondelete="CASCADE"))
    trip_id: Mapped[int] = mapped_column(ForeignKey("trip.trip_id", ondelete="CASCADE"))
    joinedAt: Mapped[datetime] = mapped_column(server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="memberships")
    trip: Mapped["Trip"] = relationship(back_populates="members")

    __table_args__ = (
        UniqueConstraint("user_id", "trip_id", name="unique_user_trip"),
    )

    

    def __repr__(self):
        return f"TripMember(trip_member_id={self.trip_member_id}, user_id={self.user_id}, trip_id={self.trip_id})"