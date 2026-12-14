from faker import Faker
import random
from datetime import datetime
from sqlalchemy.orm import Session 
from sqlalchemy import select

from crud.user_crud import create_user
from crud.trip_crud import create_trip
from crud.trip_member_crud import create_trip_member
from crud import payment
from schema.payment_schema import PaymentCreate
from entities import User, TripMember
from schema.trip_schema import TripCreate
from routers.auth import get_hash_password
import logging

logger = logging.getLogger(__name__)

fake = Faker("es_ES")

def seed_user(session: Session, n: int = 40): 
    users = []

    password = get_hash_password("ianronco2006")
    users.append(create_user(session, "Tester", "tester@gmail.com", password).user_id)
    users.append(create_user(session, "Tester2", "tester2@gmail.com", password).user_id)
    for _ in range(n): 
        user_name = fake.name()
        email = fake.email()
        user = create_user(session, user_name, email, password).user_id
        users.append(user)

    return users    

def create_default_trips(session): 
        trips = []
        trip1 = create_trip(session, TripCreate(trip_name="Bilbao", creator_id=1, currency="EUR")).trip_id
        trips.append(trip1)
        trip2 = create_trip(session, 
                            TripCreate(trip_name="Sevilla", creator_id=2, 
                                       currency="EUR", start_date=datetime(year=2027, month=1, day=27))).trip_id
        trips.append(trip2)
        trip3 = create_trip(session, 
                            TripCreate(trip_name="Interrail", creator_id=1, currency="EUR",
                                       end_date=datetime(year=2027, month=8, day=15))).trip_id
        trips.append(trip3)
        trip4 = create_trip(session, 
                            TripCreate(trip_name="San Jose", creator_id=1, currency="EUR", 
                                       start_date=datetime(year=2025, month=6, day=2), end_date=datetime(year=2025, month=6, day=6)))
        trips.append(trip4.trip_id)

        return trips

def seed_trips(session: Session, users: list[User], n: int = 7): 
    trips = []
    trip_creators = []
    
    trips = create_default_trips(session)

    
    for _ in range(n): 
        name = fake.country()
        creator_id = fake.random_element(users)
        curr = "EUR"
        trip_create = TripCreate(trip_name=name, creator_id=creator_id, currency=curr)
        trip = create_trip(session, trip_create).trip_id
        trips.append(trip)

        trip_creators.append((creator_id, trip))

    return (trips, trip_creators)

def seed_trip_member(session: Session, users: list[int], trips: list[int], creators: list[(int,int)]) -> list[int]:
    
    trip_member_ids = []
    pairs = []      # los fijos de antes

    pairs.append((2,1)) # Tester2 in trip 1 

    for u in users[3:-1]:
        if (u, random.choice(trips)) not in creators: 
            pairs.append((u, random.choice(trips)))

    for user, trip in pairs: 
        trip_member_ids.append(create_trip_member(session, user, trip).trip_member_id)

    return trip_member_ids

def seed_payment(session: Session, trip_member: list[int]): 
    payments = []

    for i in range(0, 6): 
        new  = payment.create(session, 1, 1, PaymentCreate(paid_by=1, amount=random.randint(0,256), name=f"Pago {i}")) 
        payments.append(new)

    payments.append(payment.create(
        session, 1, 1,
        PaymentCreate(
            paid_by=1, amount=10000, name="test name", description="seed data with description not null" 
        )
    ))

    for i in range (0,1): 
        new  = payment.create(session, 2, 2, PaymentCreate(paid_by=2, amount=random.randint(0,256), name=f"Pago {i}"))
        payments.append(new)
                    
    return payments