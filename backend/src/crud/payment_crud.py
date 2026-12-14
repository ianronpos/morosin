from entities import Payment
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging
from collections import defaultdict
from .exceptions import (
    PaymentHaveDependencyError,
    PaymentNotFound,
    PaymentDifferentCreatorException,
    PaymentInvalidFormat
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
            
    payment = Payment(
        **data.model_dump(),  
        created_by=creator_id, 
        trip_id=trip_id
    )        
    
    session.add(payment)
    session.commit()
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


def get_balances(session: Session, trip_id: int) -> dict[int, int]: 
    """
    Obtiene todos pagos del viaje y los devuelve en forma de diccionario [user_id, dueda]
    """

    # FIXME: Revisar si debo de coger le payment o  payment split
    payments = session.execute(select(Payment.paid_by, Payment.amount).where(Payment.trip_id == trip_id)).all()

    balances: dict[int, int] = defaultdict(int) # Inicia todos los valores de las claves a 0
    for user, amount in payments:  
        balances[user] += amount

    return balances

def check_creator(session: Session, user_id: int, trip_id: int, payment_id: int): 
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