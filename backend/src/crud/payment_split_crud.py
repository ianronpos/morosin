from sqlalchemy.orm import Session
from sqlalchemy import select, delete
import logging 

from schema.payment_split_schema import PaymentSplitCreate
from entities import PaymentSplit

logger = logging.getLogger(__name__)


def add_member(session: Session, data: PaymentSplitCreate, payment_id: int) -> PaymentSplit:
    for id in data.user_ids: 
        # Check if the new user is in the payment 

        # Add to the payment  
        pass  


def remove_member(session: Session) -> PaymentSplit: 
    pass
 