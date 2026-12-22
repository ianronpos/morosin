"""
Tests del cálculo de deudas: algoritmos (sin BD), saldos (get_balances) y
liquidación completa (calcula_deudas).

Todas las cantidades van en céntimos.

Los tests con BD usan una sesión dentro de una transacción que se deshace al
final, así los viajes y pagos que se crean aquí no afectan a otros tests.
"""
from collections import defaultdict
from itertools import combinations
import random

import pytest

from crud import payment
from crud.exceptions import InconsistenceBalanceError
from crud.payment_crud import get_balances
from crud.trip_crud import create_trip
from crud.trip_member_crud import create_trip_member
from entities import Payment
from schema.payment_schema import PaymentCreate
from schema.trip_schema import TripCreate
from services.debt_algorithms import settle_debts, settle_group, max_zero_groups
from services.debts import calcula_deudas, MAX_EXACT_PEOPLE
from .seed_data import TESTER, TESTER2
from .utils import test_engine, LocalSession

USER3 = 3  # Usuario aleatorio del seed, no pertenece a los viajes 1-4
SEED_TRIPS = range(1, 12)


# ---------------------------------------------------------------- helpers

def apply_transfers(balances: dict[int, int], transfers) -> dict[int, int]:
    """Aplica las transferencias a los saldos y devuelve los saldos resultantes."""
    result = defaultdict(int, balances)
    for debtor, creditor, amount in transfers:
        result[debtor] += amount
        result[creditor] -= amount
    return dict(result)


def assert_settles(balances: dict[int, int], transfers) -> None:
    """Comprueba que las transferencias son válidas y dejan todos los saldos a 0."""
    for debtor, creditor, amount in transfers:
        assert isinstance(amount, int)
        assert amount > 0
        assert balances[debtor] < 0, f"{debtor} paga pero no debía dinero"
        assert balances[creditor] > 0, f"{creditor} cobra pero no le debían dinero"

    assert all(v == 0 for v in apply_transfers(balances, transfers).values())


def brute_force_min_transfers(balances: dict[int, int]) -> int:
    """n - g por fuerza bruta (g = máximo de grupos de suma 0). Solo para n pequeño."""
    people = [p for p, b in balances.items() if b != 0]

    def max_groups(remaining: tuple) -> int:
        if not remaining:
            return 0
        best = 0
        first, rest = remaining[0], remaining[1:]
        for k in range(len(rest) + 1):
            for others in combinations(rest, k):
                group = (first, *others)
                if sum(balances[p] for p in group) == 0:
                    left = tuple(p for p in rest if p not in others)
                    best = max(best, 1 + max_groups(left))
        return best

    return len(people) - max_groups(tuple(people))


def random_balances(rng: random.Random, n: int) -> dict[int, int]:
    """Saldos aleatorios (distintos de 0) que suman 0."""
    values = [rng.choice([-1, 1]) * rng.randint(1, 5000) for _ in range(n - 1)]
    last = -sum(values)
    if last == 0:
        values[0] += 1
        last -= 1
    return {i + 1: v for i, v in enumerate([*values, last])}


@pytest.fixture
def session():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = LocalSession(join_transaction_mode="create_savepoint", bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def trip_id(session) -> int:
    """Viaje nuevo, sin pagos, con miembros Tester, Tester2 y el usuario 3."""
    trip = create_trip(session, TripCreate(trip_name="Debts test", creator_id=TESTER, currency="EUR"))
    create_trip_member(session, TESTER2, trip.trip_id)
    create_trip_member(session, USER3, trip.trip_id)
    return trip.trip_id


def add_payment(session, trip_id: int, paid_by: int, amount: int, participants: list[int]):
    data = PaymentCreate(paid_by=paid_by, amount=amount, name="test", participants=participants)
    return payment.create(session, paid_by, trip_id, data)


# ---------------------------------------------------------------- settle_group

@pytest.mark.parametrize(
    "items, expected", [
        ([(1, 500), (2, -500)], [(2, 1, 500)]),
        ([(1, 1000), (2, -400), (3, -600)], [(3, 1, 600), (2, 1, 400)]),
        ([(1, 300), (2, 700), (3, -1000)], [(3, 2, 700), (3, 1, 300)]),
    ]
)
def test_settle_group(items, expected):
    assert settle_group(items) == expected


def test_settle_group_empty():
    assert settle_group([]) == []


def test_settle_group_uses_at_most_n_minus_1_transfers():
    rng = random.Random(1)
    for n in range(2, 12):
        balances = random_balances(rng, n)
        transfers = settle_group(list(balances.items()))
        assert len(transfers) <= n - 1
        assert_settles(balances, transfers)


# ---------------------------------------------------------------- max_zero_groups

@pytest.mark.parametrize(
    "amounts, expected_groups", [
        ([100, -100], 1),
        ([100, -100, 50, -50], 2),
        ([100, -60, -40], 1),
        ([100, -100, 30, -10, -20], 2),
        ([10, -10, 20, -20, 30, -30], 3),
    ]
)
def test_max_zero_groups(amounts, expected_groups):
    best, _ = max_zero_groups(amounts)
    assert best[(1 << len(amounts)) - 1] == expected_groups


# ---------------------------------------------------------------- settle_debts

def test_settle_debts_empty():
    assert settle_debts({}) == []
    assert settle_debts({1: 0, 2: 0}) == []


def test_settle_debts_ignores_zero_balances():
    transfers = settle_debts({1: 500, 2: 0, 3: -500})
    assert transfers == [(3, 1, 500)]


def test_settle_debts_finds_independent_pairs():
    # Dos parejas que se pueden liquidar por separado: 2 transferencias, no 3
    balances = {1: 500, 2: -500, 3: 300, 4: -300}
    transfers = settle_debts(balances)

    assert len(transfers) == 2
    assert_settles(balances, transfers)


def test_settle_debts_beats_greedy():
    # Grupos de suma 0: {2, 3} y {1, 4, 5} -> óptimo 3 transferencias.
    # El greedy de un solo grupo empareja 1 con 3 y necesita 4.
    balances = {1: 600, 2: 500, 3: -500, 4: -350, 5: -250}
    assert brute_force_min_transfers(balances) == 3
    assert len(settle_group(list(balances.items()))) == 4

    transfers = settle_debts(balances)
    assert len(transfers) == 3
    assert_settles(balances, transfers)


@pytest.mark.parametrize("n", range(2, 9))
def test_settle_debts_is_minimal(n):
    rng = random.Random(n)
    for _ in range(20):
        balances = random_balances(rng, n)
        # Fuerza grupos de suma 0 repitiendo valores opuestos
        if n >= 4 and rng.random() < 0.5:
            balances[1], balances[2] = 250, -250
            balances[n] -= sum(balances.values())
        transfers = settle_debts(balances)

        assert_settles(balances, transfers)
        assert len(transfers) == brute_force_min_transfers(balances)


# ---------------------------------------------------------------- get_balances (BD)

@pytest.mark.parametrize("seed_trip", SEED_TRIPS)
def test_seed_balances_sum_zero(session, seed_trip):
    balances = get_balances(session, seed_trip)
    assert sum(balances.values()) == 0


def test_balances_no_payments(session, trip_id):
    assert get_balances(session, trip_id) == {}


def test_balances_equal_split(session, trip_id):
    add_payment(session, trip_id, TESTER, 900, [TESTER, TESTER2, USER3])

    assert get_balances(session, trip_id) == {TESTER: 600, TESTER2: -300, USER3: -300}


def test_balances_remainder_goes_to_lowest_ids(session, trip_id):
    # 1000 / 3 = 333 y sobra 1 céntimo, que paga el de menor id (Tester)
    add_payment(session, trip_id, TESTER2, 1000, [TESTER, TESTER2, USER3])

    assert get_balances(session, trip_id) == {TESTER: -334, TESTER2: 667, USER3: -333}


def test_balances_payer_not_participant(session, trip_id):
    add_payment(session, trip_id, TESTER, 500, [TESTER2])

    assert get_balances(session, trip_id) == {TESTER: 500, TESTER2: -500}


def test_balances_several_payments(session, trip_id):
    add_payment(session, trip_id, TESTER, 900, [TESTER, TESTER2, USER3])   # 1:+600 2:-300 3:-300
    add_payment(session, trip_id, TESTER2, 1000, [TESTER2, USER3])         # 2:+500 3:-500
    add_payment(session, trip_id, USER3, 301, [TESTER, TESTER2])           # 3:+301 1:-151 2:-150

    assert get_balances(session, trip_id) == {TESTER: 449, TESTER2: 50, USER3: -499}


def test_balances_payment_without_participants(session, trip_id):
    session.add(Payment(trip_id=trip_id, paid_by=TESTER, created_by=TESTER, amount=500, name="sin participantes"))
    session.flush()

    with pytest.raises(InconsistenceBalanceError):
        get_balances(session, trip_id)


# ---------------------------------------------------------------- calcula_deudas (BD)

def test_debts_no_payments(session, trip_id):
    assert calcula_deudas(session, trip_id) == []


def test_debts_already_settled(session, trip_id):
    add_payment(session, trip_id, TESTER, 500, [TESTER2])
    add_payment(session, trip_id, TESTER2, 500, [TESTER])

    assert calcula_deudas(session, trip_id) == []


def test_debts_amounts_in_cents(session, trip_id):
    add_payment(session, trip_id, TESTER, 1000, [TESTER, TESTER2, USER3])

    debts = calcula_deudas(session, trip_id)

    assert sorted(debts, key=lambda d: d["from_user_id"]) == [
        {"from_user_id": TESTER2, "to_user_id": TESTER, "amount": 333},
        {"from_user_id": USER3, "to_user_id": TESTER, "amount": 333},
    ]


def test_debts_several_payments(session, trip_id):
    add_payment(session, trip_id, TESTER, 900, [TESTER, TESTER2, USER3])
    add_payment(session, trip_id, TESTER2, 1000, [TESTER2, USER3])
    add_payment(session, trip_id, USER3, 301, [TESTER, TESTER2])

    balances = get_balances(session, trip_id)
    debts = calcula_deudas(session, trip_id)
    transfers = [(d["from_user_id"], d["to_user_id"], d["amount"]) for d in debts]

    assert len(transfers) == 2
    assert_settles(balances, transfers)


@pytest.mark.parametrize("seed_trip", SEED_TRIPS)
def test_seed_debts_settle(session, seed_trip):
    balances = {u: b for u, b in get_balances(session, seed_trip).items() if b != 0}
    debts = calcula_deudas(session, seed_trip)
    transfers = [(d["from_user_id"], d["to_user_id"], d["amount"]) for d in debts]

    assert_settles(balances, transfers)
    if balances:
        assert len(transfers) == brute_force_min_transfers(balances)


def test_debts_payment_without_participants(session, trip_id):
    session.add(Payment(trip_id=trip_id, paid_by=TESTER, created_by=TESTER, amount=500, name="sin participantes"))
    session.flush()

    with pytest.raises(InconsistenceBalanceError):
        calcula_deudas(session, trip_id)


def test_debts_many_people_uses_greedy(monkeypatch):
    # Con más de MAX_EXACT_PEOPLE personas se usa settle_group (sin BD)
    rng = random.Random(7)
    balances = random_balances(rng, MAX_EXACT_PEOPLE + 2)
    monkeypatch.setattr("services.debts.get_balances", lambda session, trip_id: balances)

    debts = calcula_deudas(None, 1)
    transfers = [(d["from_user_id"], d["to_user_id"], d["amount"]) for d in debts]

    assert len(transfers) <= len(balances) - 1
    assert_settles(balances, transfers)
