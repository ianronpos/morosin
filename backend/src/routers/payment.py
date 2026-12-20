from  fastapi import APIRouter, Depends, HTTPException, status 
from  sqlalchemy.orm import  Session
from sqlalchemy.exc import IntegrityError
import logging

from crud import payment
from crud import check_user_in_trip
from database import get_session
from schema.payment_schema import * 
from schema.user_schema import UserLogued
from schema.trip_member_schema import TripMemberOut
from .auth import get_current_user
from .dependencies import require_trip_member

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["payment"], dependencies=[Depends(require_trip_member)])


@router.post("/trip/{trip_id}/payment", response_model=PaymentSummary, status_code=status.HTTP_201_CREATED)
def create_payment(
    trip_id: int,
    data: PaymentCreate,
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
): 
    return payment.create(session, user.user_id, trip_id, data)

@router.patch("/trip/{trip_id}/payment/{payment_id}", response_model=PaymentSummary, status_code=status.HTTP_200_OK)
def update_payment(
    trip_id: int, 
    payment_id: int, 
    data: PaymentUpdate, 
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
): 
    # Check if the user is the owner
    payment.check_creator(session, user.user_id, payment_id, trip_id) 

    logger.info('\n, el patch comprueba el creador')

    #Update and return Payment
    return payment.update_payment(session, trip_id, payment_id, data)

@router.get("/trip/{trip_id}/payment/{payment_id}", response_model=PaymentSummary, status_code=status.HTTP_200_OK) 
def get_payment(
    trip_id: int, 
    payment_id: int, 
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
): 
    # check payment pertenece a trip
    payment.check_payment_trip(session, trip_id, payment_id)

    return payment.get_by_id(session, payment_id)

@router.get("/trip/{trip_id}/payments", response_model=list[PaymentSummary], status_code=status.HTTP_200_OK)
def get_payments(
    trip_id: int, 
    user: UserLogued = Depends(get_current_user),
    session: Session = Depends(get_session),
): 
    logger.info(f"User: {user.user_id} is getting all payments from trip {trip_id}")
    return payment.get_by_trip(session, trip_id)

@router.delete("/trip/{trip_id}/payment/{payment_id}",  status_code=status.HTTP_200_OK)
def delete_payment( 
    trip_id: int, 
    payment_id: int, 
    user: UserLogued = Depends(get_current_user),
    session: Session = Depends(get_session),
): 
    payment.check_creator(session, user.user_id, payment_id, trip_id)
    payment.delete_payment(session, payment_id)