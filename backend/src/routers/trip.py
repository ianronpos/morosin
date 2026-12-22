from fastapi import APIRouter, Depends, HTTPException, status
from database import get_session
from crud import trip_crud
from schema.trip_schema import TripCreate, TripOut, TripUpdate
from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError
from schema.user_schema import UserLogued
from .auth import get_current_user
from .dependencies import get_trip_if_member
from entities import Trip
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/trip", tags=["trip"])

@router.post("/", response_model=TripOut, status_code=status.HTTP_201_CREATED)
def create_trip(
        trip_create: TripCreate, 
        session: Session = Depends(get_session),
        user: UserLogued = Depends(get_current_user)
): 
    if trip_create.creator_id != user.user_id: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tienes que ser el creador del viaje a crear")

    try: 
        trip = trip_crud.create_trip(session, trip_create)
        return trip
    except IntegrityError: 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail={"Campos no validos"})

@router.get("/{trip_id}", response_model=TripOut, status_code=status.HTTP_200_OK)
def get_trip(
    trip: Trip = Depends(get_trip_if_member)
): 
    return trip

@router.get("/me/all", response_model=list[TripOut], status_code=status.HTTP_200_OK)
def get_trips(
    session: Session = Depends(get_session),
    user: UserLogued = Depends(get_current_user)
): 

    trips: list[Trip] = trip_crud.get_trips(session, user)
    return trips

@router.patch("/update/{trip_id}", response_model=TripOut, status_code=status.HTTP_200_OK)
def update_trip(
    data: TripUpdate, 
    user: UserLogued = Depends(get_current_user),
    session: Session = Depends(get_session)
): 
    return trip_crud.update_trip(session, data, user.user_id)


@router.delete("/delete/{trip_id}", status_code=status.HTTP_200_OK)
def delete_trip(
    trip_id: int, 
    user: UserLogued = Depends(get_current_user),
    session: Session = Depends(get_session)
): 

    trip_crud.delete_trip(session, trip_id, user.user_id)