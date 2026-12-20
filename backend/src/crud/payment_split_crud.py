from sqlalchemy.orm import Session
from sqlalchemy import select, delete
import logging 

from schema.payment_split_schema import PaymentSplitCreate
from entities import PaymentSplit
from crud.trip_member_crud import check_user_in_trip

logger = logging.getLogger(__name__)


def add_member(session: Session, data: PaymentSplitCreate, payment_id: int, trip_id: int) -> PaymentSplit:
    response = []
    for id in data.user_ids: 
        # Check if the new user is in the payment 
        check_user_in_trip(session, trip_id, id)

        # Add to the payment  
        ps = PaymentSplit(user_id=id, payment_id=payment_id)
        session.add(ps)
        response.append(ps)

    session.commit()

    return response

def remove_member(session: Session, user_id: int, payment_id: int) -> PaymentSplit: 
    session.execute(delete(PaymentSplit).where(PaymentSplit.user_id==user_id, PaymentSplit.payment_id==payment_id))
 