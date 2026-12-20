from entities import Payment, PaymentSplit
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging
from collections import defaultdict
from .exceptions import (
    PaymentHaveDependencyError,
    PaymentNotFound,
    PaymentDifferentCreatorException,
    PaymentInvalidFormat,
    InconsistenceBalanceError
)
from .trip_member_crud import check_user_in_trip
from schema.payment_schema import PaymentUpdate, PaymentCreate

logger = logging.getLogger(__name__)

def get_by_id(session: Session, payment_id: int) -> Payment: 
    try: 
        payment = session.execute(select(Payment).where(Payment.payment_id==payment_id)).scalar_one_or_none()
        if payment is None: 
            raise PaymentNotFound(payment_id)
        return payment
    except IntegrityError as  exc: 
        raise PaymentNotFound(payment_id) from exc
        
def create(session: Session, creator_id: int, trip_id: int, data: PaymentCreate) -> Payment: 
    # Check users in the trip
    check_user_in_trip(session, trip_id, creator_id) 
    check_user_in_trip(session, trip_id, data.paid_by) 
    for user in data.participants: 
        check_user_in_trip(session, trip_id, user)
            
    payment = Payment(
        **data.model_dump(exclude="participants "),  
        created_by=creator_id, 
        trip_id=trip_id
    )        
    
    payment.splits = [PaymentSplit(user_id=u) for u in data.participants]
    session.add(payment)
    session.commit()

    logger.info(
        "Payment created payment_id=%s, trip_id=%s created_by=%s paid_by=%s amount=%s participants=%s", 
                payment.payment_id, payment.trip_id, payment.created_by, payment.paid_by, payment.amount, data.participants)
    
    return payment
        
def update_payment(session: Session, trip_id: int, payment_id:int, data: PaymentUpdate) -> Payment: 
    values = data.model_dump(exclude_unset=True)
    if not values: 
        return  # No hay nada que actualizar

    payment = session.get(Payment, payment_id)

    if payment is None: 
        raise PaymentNotFound(payment_id)

    for name, value in values.items(): 
        
        # If paid_by is changed, check if the on the trip
        if name == "paid_by": 
            check_user_in_trip(session, trip_id, user_id=value)
        
        setattr(payment, name,  value)

    try: 
        session.commit()
    except IntegrityError as exc: 
        raise PaymentInvalidFormat(str(exc))
    return payment

def delete_payment(session: Session, payment_id: int) -> None: 
    try: 
        session.execute(delete(Payment).where(Payment.payment_id==payment_id))
        session.commit()
    except IntegrityError: 
        raise PaymentHaveDependencyError(payment_id)

def check_payment_trip(session: Session, trip_id: int, payment_id: int): 
    stmt = session.execute(select(Payment).where(Payment.trip_id==trip_id, Payment.payment_id==payment_id)).scalar_one_or_none()
    if stmt is None: 
        raise PaymentNotFound(payment_id)


def get_balances(session: Session, trip_id: int) -> dict[int, int]: 
    """
    Calcula el saldo en centimos de cada usuario del viaje: {user_id: saldo}.
    saldo > 0 -> le deben dinero; saldo < 0 -> debe dinero.

    Cada pago suma su importe a quien lo pago (paid_by) y se reparte a partes
    iguales entre sus participantes (payment_split). Los centimos que sobran de
    la division se asignan a los participantes de menor user_id, asi la suma de
    todos los saldos es siempre 0.
    """
    payments = session.execute(
        select(Payment.payment_id, Payment.paid_by, Payment.amount).where(Payment.trip_id == trip_id)
    ).all()

    participants: dict[int, list[int]] = defaultdict(list)
    rows = session.execute(
        select(PaymentSplit.payment_id, PaymentSplit.user_id)
        .join(Payment, Payment.payment_id == PaymentSplit.payment_id)
        .where(Payment.trip_id == trip_id)
        .order_by(PaymentSplit.payment_id, PaymentSplit.user_id)
    ).all()
    for payment_id, user_id in rows:
        participants[payment_id].append(user_id)

    balances: dict[int, int] = defaultdict(int) # Inicia todos los valores de las claves a 0
    for payment_id, paid_by, amount in payments:
        users = participants.get(payment_id)
        if not users:
            # Un pago sin participantes no se puede repartir
            raise InconsistenceBalanceError(trip_id)

        balances[paid_by] += amount
        share, remainder = divmod(amount, len(users))
        for i, user_id in enumerate(users):
            balances[user_id] -= share + (1 if i < remainder else 0)

    return dict(balances)

def check_creator(session: Session, user_id: int, payment_id: int, trip_id: int): 
    check_payment_trip(session, trip_id, payment_id)
    payment = session.get(Payment, payment_id)

    if payment is None: 
        raise PaymentNotFound(payment_id)

    if payment.created_by != user_id: 
        raise PaymentDifferentCreatorException(user_id, payment_id)

def get_by_trip(session: Session, trip_id: int): 
    stmt = session.execute(
        select(Payment)
        .where(Payment.trip_id==trip_id)
        .order_by(Payment.createdAt.desc())
    ).scalars().all()

    return stmt