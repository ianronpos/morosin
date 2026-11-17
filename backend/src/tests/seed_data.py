from faker import Faker
from datetime import datetime
from crud.user_crud import create_user
from crud.trip_crud import create_trip
from crud.trip_member_crud import create_trip_member
from crud import payment
from schema.payment_schema import PaymentCreate
from entities import User, Trip
import random
from schema.trip_schema import TripCreate
from .utils import LocalSession
from routers.auth import get_hash_password
import logging

logger = logging.getLogger(__name__)

fake = Faker("es_ES")

def seed_user(n: int = 40): 
    users = []
    try: 
        session = LocalSession()
        password = get_hash_password("ianronco2006")
        users.append(create_user(session, "Tester", "tester@gmail.com", password).user_id)
        users.append(create_user(session, "Tester2", "tester2@gmail.com", password).user_id)
        for _ in range(n): 
            user_name = fake.name()
            email = fake.email()
            user = create_user(session, user_name, email, password).user_id
            users.append(user)

    finally: 
        session.close()
    return users    

def create_default_trips(session): 
        trips = []
        trip1 = create_trip(session, TripCreate(trip_name="Bilbao", creator_id=1, currency="EUR")).trip_id
        trips.append(trip1)
        trip2 = create_trip(session, 
                            TripCreate(trip_name="Sevilla", creator_id=1, 
                                       currency="EUR", start_date=datetime(year=2027, month=1, day=27))).trip_id
        trips.append(trip2)
        trip3 = create_trip(session, 
                            TripCreate(trip_name="Interrail", creator_id=1, currency="EUR",
                                       end_date=datetime(year=2027, month=8, day=15)))
        trips.append(trip3)
        trip4 = create_trip(session, 
                            TripCreate(trip_name="San Jose", creator_id=1, currency="EUR", 
                                       start_date=datetime(year=2025, month=6, day=2), end_date=datetime(year=2025, month=6, day=6)))
        trips.append(trip4)

        return trips

def seed_trips(users: list[User], n: int = 7): 
    trips = []
    try: 
        session = LocalSession()
        
        trips = create_default_trips(session)
        
        for _ in range(n): 
            name = fake.country()
            creator_id = fake.random_element(users)
            curr = "EUR"
            trip_create = TripCreate(trip_name=name, creator_id=creator_id, currency=curr)
            trip = create_trip(session, trip_create).trip_id
            trips.append(trip)


        session.commit()
    finally: 
        session.close()
    return trips

def seed_trip_member(users: list[int], trips: list[int]): 
    trip_members = []
    try: 
        session = LocalSession()
        for i in range(3, len(users)-1): 
            random_trip = trips[random.randint(0, len(trips) -1)]
            trip_member = create_trip_member(session, users[i], random_trip).trip_member_id
            trip_members.append(trip_member)

        for i in range(1,4):
            trip_members.append(create_trip_member(session, 1, i))
        trip_members.append(create_trip_member(session,2 ,1))
    finally: 
        session.close()
    return trip_member

def seed_payment(trip_member: list[int]): 
    payments = []
    try: 
        session = LocalSession()
        for i in range(0, 6): 
            new  = payment.create(session, 1, 1, PaymentCreate(1, random.randint(0,256), "Pago {i}"))
            payments.append(new)

        for i in range (0,1): 
            new  = payment.create(session, 2, 1, PaymentCreate(2, random.randint(0,256), "Pago {i}"))
            payments.append(new)
                        
    finally: 
        session.close()
    return payments