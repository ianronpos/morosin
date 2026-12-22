"""
Datos de prueba para la base de datos de test.

El seed es determinista (semillas fijas para Faker y random), así que los ids
generados son siempre los mismos en una BD recién creada. Los tests dependen
de esos ids, resumidos aquí:

Usuarios
    1  Tester   (tester@gmail.com)   contraseña: peepoclown (constante PASSWORD)
    2  Tester2  (tester2@gmail.com)  contraseña: peepoclown (constante PASSWORD)
    3+ usuarios aleatorios. Ninguno pertenece a los viajes 1-4.

Viajes
    1  Bilbao     creador 1, miembros [1, 2]
    2  Sevilla    creador 2, miembros [2]          (Tester NO es miembro)
    3  Interrail  creador 1, miembros [1]          (solo end_date)
    4  San Jose   creador 1, miembros [1]          (2025-06-02 -> 2025-06-06)
    5-11          creador aleatorio (nunca 1 ni 2), con miembros aleatorios.
                  Tester no es miembro de ninguno. No existe el viaje 12+.

Pagos
    1-7   viaje 1, creados y pagados por Tester. El 7 tiene descripción.
    8     viaje 2, creado por Tester2.
    9-51  viajes 5-11, aleatorios.
    52    viaje 1, creado por Tester2 (Tester no puede borrarlo).
"""
import logging
import random
from datetime import datetime

from faker import Faker
from sqlalchemy.orm import Session

from crud import payment
from crud.trip_crud import create_trip
from crud.trip_member_crud import create_trip_member
from crud.user_crud import create_user
from routers.auth import get_hash_password
from schema.payment_schema import PaymentCreate
from schema.trip_schema import TripCreate

logger = logging.getLogger(__name__)

SEED = 2006
PASSWORD = "peepoclown"

TESTER = 1
TESTER_NAME = "Tester"
TESTER2 = 2

N_RANDOM_USERS = 40
N_RANDOM_TRIPS = 7
N_RANDOM_PAYMENTS = 43  # Pagos 9-51

fake = Faker("es_ES")


def seed_users(session: Session, n: int = N_RANDOM_USERS) -> list[int]:
    # Se hashea una sola vez: bcrypt es lento a propósito
    password = get_hash_password(PASSWORD)

    users = [
        create_user(session, TESTER_NAME, "tester@gmail.com", password).user_id,
        create_user(session, "Tester2", "tester2@gmail.com", password).user_id,
    ]
    assert users == [TESTER, TESTER2], "La BD de test no estaba vacía"

    for _ in range(n):
        # unique evita choques con las restricciones UNIQUE de user_name y email
        user = create_user(session, fake.unique.name(), fake.unique.email(), password)
        users.append(user.user_id)

    return users


def seed_default_trips(session: Session) -> list[int]:
    trips = [
        TripCreate(trip_name="Bilbao", creator_id=TESTER, currency="EUR"),
        TripCreate(trip_name="Sevilla", creator_id=TESTER2, currency="EUR",
                   start_date=datetime(2027, 1, 27)),
        TripCreate(trip_name="Interrail", creator_id=TESTER, currency="EUR",
                   end_date=datetime(2027, 8, 15)),
        TripCreate(trip_name="San Jose", creator_id=TESTER, currency="EUR",
                   start_date=datetime(2025, 6, 2), end_date=datetime(2025, 6, 6)),
    ]
    trip_ids = [create_trip(session, t).trip_id for t in trips]

    # El creador ya se añade como miembro en create_trip
    create_trip_member(session, TESTER2, trip_ids[0])

    return trip_ids


def seed_random_trips(session: Session, rng: random.Random, users: list[int],
                      n: int = N_RANDOM_TRIPS) -> dict[int, list[int]]:
    """Crea n viajes aleatorios y devuelve {trip_id: [miembros]}."""
    # Tester y Tester2 quedan fuera para que los tests sepan exactamente en qué viajes están
    pool = [u for u in users if u not in (TESTER, TESTER2)]
    members: dict[int, list[int]] = {}

    for _ in range(n):
        creator, *others = rng.sample(pool, k=rng.randint(1, 5))
        trip = create_trip(session, TripCreate(trip_name=fake.country(), creator_id=creator, currency="EUR"))

        for user in others:
            create_trip_member(session, user, trip.trip_id)

        members[trip.trip_id] = [creator, *others]

    return members


def new_payment(session: Session, rng: random.Random, trip_id: int, created_by: int,
                paid_by: int, participants: list[int], name: str, description: str | None = None):
    data = PaymentCreate(
        paid_by=paid_by,
        amount=rng.randint(100, 20000),  # En céntimos: de 1 € a 200 €
        name=name,
        description=description,
        participants=participants,
    )
    return payment.create(session, created_by, trip_id, data)


def seed_payments(session: Session, rng: random.Random, random_trips: dict[int, list[int]]) -> None:
    trip1_members = [TESTER, TESTER2]

    # 1-7: viaje 1, de Tester
    for i in range(1, 7):
        new_payment(session, rng, 1, TESTER, TESTER, trip1_members, f"Pago {i}")
    new_payment(session, rng, 1, TESTER, TESTER, trip1_members, "Cena",
                description="seed data with description not null")

    # 8: viaje 2, de Tester2
    new_payment(session, rng, 2, TESTER2, TESTER2, [TESTER2], "Entradas Alcázar")

    # 9-51: viajes aleatorios
    for i in range(N_RANDOM_PAYMENTS):
        trip_id = rng.choice(list(random_trips))
        members = random_trips[trip_id]
        payer = rng.choice(members)
        participants = rng.sample(members, k=rng.randint(1, len(members)))
        new_payment(session, rng, trip_id, payer, payer, participants, f"Gasto {i + 1}")

    # 52: viaje 1, de Tester2
    p = new_payment(session, rng, 1, TESTER2, TESTER2, trip1_members, "Gasolina")
    assert p.payment_id == 52, "Los ids de pagos no coinciden con los que esperan los tests"


def seed_database(session: Session) -> None:
    """Llena una BD vacía. Los ids solo son los esperados si las tablas son nuevas."""
    Faker.seed(SEED)
    fake.unique.clear()
    rng = random.Random(SEED)

    users = seed_users(session)
    seed_default_trips(session)
    random_trips = seed_random_trips(session, rng, users)
    seed_payments(session, rng, random_trips)

    logger.info("Seed loaded users=%s trips=%s payments=%s",
                len(users), 4 + len(random_trips), 8 + N_RANDOM_PAYMENTS + 1)
