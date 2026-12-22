from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session 
import logging

from database import get_session 
from schema.payment_split_schema import PaymentSplitOut, PaymentSplitCreate
from schema.user_schema import UserLogued
from .auth import get_current_user
from .dependencies import require_trip_member 
from crud.payment_crud import check_creator, delete_payment
from crud import payment_split_crud as payment_split

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/trip",  tags=["payment_split"], dependencies=[Depends(require_trip_member)])

@router.post("/{trip_id}/payment/{payment_id}/participants", response_model=list[PaymentSplitOut], status_code=status.HTTP_201_CREATED)

def add_member(
    trip_id: int, 
    payment_id: int, 
    data: PaymentSplitCreate, 
    session: Session = Depends(get_session),  
    user: UserLogued = Depends(get_current_user)
): 
    # Check if the creator is trying to add a new member 
    check_creator(session, user.user_id, payment_id, trip_id)

    return payment_split.add_member(session, data, payment_id, trip_id)

@router.delete("/{trip_id}/payment/{payment_id}/participants/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member( 
    trip_id: int, 
    payment_id: int, 
    user_id: int, 
    session: Session = Depends(get_session), 
    user: UserLogued = Depends(get_current_user)
): 
    check_creator(session, user.user_id, payment_id, trip_id)

    # Check if is the last memeber 
    last = payment_split.check_last_member(session, payment_id)

    payment_split.remove_member(session, user_id, payment_id)

    if last:  # Avisar en el front de que se va a borrar el pago
        delete_payment(session, payment_id)
    
