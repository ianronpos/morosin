from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session 
from sqlalchemy import select
from entities import Trip, User, TripMember
from .auth import get_current_user
from database import get_session
from crud.trip_crud import get_trip
from crud.exceptions import TripNotFound
import logging

logger = logging.getLogger(__name__)

def get_trip_if_member(
        trip_id: int, 
        user: User = Depends(get_current_user),
        session: Session = Depends(get_session)
) -> Trip: 

    # Get and check if trip exists
    trip = get_trip(session, trip_id)

    if trip is None: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")

    # Check if user is in trip
    is_member = session.execute(
        select(TripMember).where(
            TripMember.user_id==user.user_id, 
            TripMember.trip_id==trip_id
        )
    ).scalar_one_or_none()

    if is_member is None: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The user is not in the trip")

    return trip