from entities import Trip, TripMember
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .exceptions import TripNotFound, TripDateCoherence, TripHaveDependencyError, HaveNoTrips, TripNotCreatorError
from schema.trip_schema import TripCreate, TripUpdate
from schema.user_schema import UserLogued
import logging

logger = logging.getLogger(__name__)

def create_trip(session: Session, trip_create: TripCreate, creator_id: int) -> Trip:
    # El creador sale del token, no del body
    trip = Trip(**trip_create.model_dump(), creator_id=creator_id)

    # El creador es el primer miembro. Al ir por la relación, SQLAlchemy inserta
    # el viaje y el miembro en la misma transacción y rellena el trip_id solo.
    trip.members = [TripMember(user_id=trip.creator_id)]

    session.add(trip)
    session.commit()
    return trip
   

def update_trip(session: Session, data: TripUpdate, user_id: int, trip_id: int) -> Trip: 
    trip = get_trip(session, trip_id)
    if not trip: 
        raise TripNotFound(trip_id)

    if user_id != trip.creator_id: 
        raise TripNotCreatorError(user_id)

    check_date_coherence(trip, data)

    values = data.model_dump(exclude_unset=True)

    if not values: 
        return 

    for name, value in values.items(): 
        setattr(trip, name, value)


    session.commit()
    return trip

def check_date_coherence(trip: Trip, data: TripUpdate):
    """
    Comprueba que las fechas del viaje quedan coherentes tras aplicar el update.
    Las fechas que no vienen en `data` se toman de la BD (`trip`).
    """
    start_date = data.start_date if data.start_date is not None else trip.start_date
    end_date = data.end_date if data.end_date is not None else trip.end_date

    if start_date is not None and end_date is not None and start_date >= end_date:
        raise TripDateCoherence(start_date, end_date)


def get_trip(session: Session, trip_id: int) -> Trip: 
    trip = session.execute(select(Trip).where(Trip.trip_id==trip_id)).scalar_one_or_none()
    return trip

def get_trips(session: Session, user: UserLogued) -> list[Trip]: 
    trip_ids = session.execute(select(Trip).join(TripMember).where(TripMember.user_id==user.user_id)).scalars().all()

    if trip_ids == []: 
        raise HaveNoTrips(user)

    return trip_ids

def delete_trip(session: Session, trip_id: int, user_id: int):     
    trip = get_trip(session, trip_id)
    if trip is None: 
        raise TripNotFound(resource_id=trip_id)
    
    if trip.creator_id != user_id: 
        raise TripNotCreatorError(user_id)
    
    try: 
        session.execute(
            delete(Trip).where(
                Trip.trip_id==trip_id, 
                Trip.creator_id==user_id
            )
        )
        session.commit()
    except IntegrityError: 
        raise TripHaveDependencyError(trip_id)
