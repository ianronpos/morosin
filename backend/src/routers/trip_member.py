from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError
import logging
from schema.user_schema import UserLogued
from .auth import get_current_user
from entities import trip_member
from database import get_session
from crud import trip_member_crud, trip_crud
from schema.trip_member_schema import * 
from crud.exceptions import TripNotFound, InvalidCredentials

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/trip-member", tags=["trip_member"])

@router.post("/", response_model=TripMemberOut, status_code=status.HTTP_201_CREATED)
def create_trip_member(trip_member: TripMemberCreate, 
                       session: Session = Depends(get_session), 
                        user: UserLogued = Depends(get_current_user)):

    # Check if trip exists
    if(trip_crud.get_trip(session, trip_member.trip_id) is None): 
        raise TripNotFound(trip_member.trip_id)

    trip_member = trip_member_crud.create_trip_member(session, user.user_id, trip_member.trip_id)
    return trip_member


@router.get("/{trip_id}/members/{user_id}", response_model=TripMemberOut, status_code=status.HTTP_200_OK)
def get_trip_member(trip_id: int,
                    user_id: int, 
             session: Session = Depends(get_session),
             user: UserLogued = Depends(get_current_user)
): 
    if user.user_id != user_id: 
        raise InvalidCredentials()
    return trip_member_crud.get_trip_member(session, trip_id, user.user_id)

@router.delete("/delete/{trip_id}", status_code=status.HTTP_200_OK)
def delete_trip_member(trip_id: int, 
                       session: Session = Depends(get_session),
                       user: UserLogued = Depends(get_current_user)
): 
    trip_member = trip_member_crud.get_trip_member(session, trip_id, user.user_id)
    if trip_member is not None: 
        trip_member_crud.delete_trip_member(session, trip_member.trip_member_id)
