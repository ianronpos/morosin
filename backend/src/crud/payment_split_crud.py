from sqlalchemy.orm import Session
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
import logging 

from schema.payment_split_schema import PaymentSplitCreate
from entities import PaymentSplit
from crud.trip_member_crud import check_user_in_trip
from crud.exceptions import PaymentSplitCreateException, PaymentSplitNotFound

logger = logging.getLogger(__name__)


def add_member(session: Session, data: PaymentSplitCreate, payment_id: int, trip_id: int) -> list[PaymentSplit]:
    response = []
    for id in data.user_ids: 
        # Check if the new user is in the trip
        check_user_in_trip(session, trip_id, id)

        # Add to the payment  
        ps = PaymentSplit(user_id=id, payment_id=payment_id)
        session.add(ps)
        response.append(ps)

    try: 
        session.commit()
    except IntegrityError as exc: 
        # Some user was already a participant of the payment
        session.rollback()
        raise PaymentSplitCreateException(payment_id) from exc

    return response

def remove_member(session: Session, user_id: int, payment_id: int) -> None: 
    result = session.execute(delete(PaymentSplit).where(PaymentSplit.user_id==user_id, PaymentSplit.payment_id==payment_id))

    if result.rowcount == 0: 
        raise PaymentSplitNotFound(payment_id, user_id)

    session.commit()

def check_last_member(session: Session, payment_id: int) -> bool: 
    stmt = session.execute(select(PaymentSplit).where(PaymentSplit.payment_id==payment_id)).scalars().all()

    if len(stmt) == 1: 
        return True
    else:
        return False