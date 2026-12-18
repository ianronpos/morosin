from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from entities import TripMember
from .exceptions import TripMemberCreateException, UserNotInTrip, TripMemberNotFound
from schema.user_schema import UserLogued
from schema.trip_member_schema import TripMemberOut

import logging 
logger = logging.getLogger(__name__)

def create_trip_member(session: Session, user_id: int, trip_id: int) -> TripMemberOut: 
    trip_member = TripMember(user_id=user_id, trip_id = trip_id)
    try: 
        session.add(trip_member)
        session.commit()
        return trip_member
    except IntegrityError: 
        raise TripMemberCreateException(value=trip_id)

def get_trip_member(session: Session, trip_id: int, user_id: int)-> TripMember: 
    trip_member = session.execute(select(TripMember).where(TripMember.trip_id==trip_id, TripMember.user_id==user_id)).scalar_one_or_none()
    if trip_member is None: 
        raise TripMemberNotFound(user_id, trip_id)
    return trip_member

def get_all_trip_member(session: Session, trip_id: int) -> TripMember: 
    stmt = session.execute(
        select(TripMember).where(
            TripMember.trip_id==trip_id
    )).scalars().all()

    if stmt == []: 
        raise  TripMemberNotFound(trip_id=trip_id, user_id=None)

    return stmt


def delete_trip_member(session: Session, trip_member_id: int) -> None: 
    session.execute(delete(TripMember).where(TripMember.trip_member_id==trip_member_id))
    session.commit()

def check_user_in_trip(session: Session, trip_id: int, user_id: int) -> TripMember:    
    res = session.execute(select(TripMember).where(TripMember.user_id==user_id, TripMember.trip_id==trip_id)).scalar_one_or_none()

    if res is None: 
        raise UserNotInTrip(user_id, trip_id) 
    return res

def share_a_trip(session: Session, user_id1: int, user_id2: int) -> bool: 
    res1 = session.execute(select(TripMember.trip_id).where(TripMember.user_id==user_id1)).scalars().all()
    res2 = session.execute(select(TripMember.trip_id).where(TripMember.user_id==user_id2)).scalars().all()

    # Comprobar que la interseccion de ambos conjuntos no es nula
    if set(res1) & set(res2): 
        return True
    else: 
        return False