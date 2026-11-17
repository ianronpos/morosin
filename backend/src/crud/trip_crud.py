from entities import Trip, TripMember, User
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .exceptions import TripNotFound, TripDateCoherence, TripHaveDependencyError, HaveNoTrips, TripNotCreatorError
from schema.trip_schema import TripCreate, TripUpdate
from schema.user_schema import UserLogued
from .trip_member_crud import create_trip_member
import logging

logger = logging.getLogger(__name__)

def create_trip(session: Session, trip_create: TripCreate) -> Trip:
    trip = Trip(trip_name=trip_create.trip_name, 
                creator_id=trip_create.creator_id, 
                currency=trip_create.currency,
                start_date=trip_create.start_date, 
                end_date=trip_create.end_date
    )

    session.add(trip)

    session.commit()
    create_trip_member(session, trip.creator_id, trip.trip_id)
    return trip
   

def update_trip(session: Session, data: TripUpdate, user_id: int) -> Trip: 
    trip = get_trip(session, data.trip_id)
    if not trip: 
        raise TripNotFound(data.trip_id)

    if user_id != trip.creator_id: 
        raise TripNotCreatorError(user_id)

    check_date_coherence(session, data)

    values = data.model_dump(exclude_unset=True)

    if not values: 
        return 

    for name, value in values.items(): 
        setattr(trip, name, value)


    session.commit()
    return trip

def check_date_coherence(session, trip: TripUpdate): 
    if trip.start_date is not None and trip.end_date is not None:
        if trip.start_date >= trip.end_date: 
            raise TripDateCoherence(trip.start_date, trip.end_date) 
    elif trip.start_date is not None and trip.end_date is None: 
        
        trip_db = get_trip(session, trip.trip_id)
        end_date = trip_db.end_date if trip_db.end_date is not None else None
        
        if end_date is not None and trip.start_date >= end_date: 
            raise TripDateCoherence(trip.start_date, end_date)

    elif trip.start_date is None and trip.end_date is not None: 
        trip_db = get_trip(session, trip.trip_id)
        start_date = trip_db.start_date if trip_db.start_date is not None else None 
        
        
        if start_date is not None and start_date >= trip.end_date: 
            raise TripDateCoherence(trip.start_date, trip.end_date)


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
