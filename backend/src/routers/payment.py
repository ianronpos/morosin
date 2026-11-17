from  fastapi import APIRouter, Depends, HTTPException, status 
from  sqlalchemy.orm import  Session
from sqlalchemy.exc import IntegrityError
import logging

from crud import payment
from crud import get_trip_member
from database import get_session
from crud.exceptions import (
    PaymentHaveDependencyError,
    PaymentNotFound,
    PaymentUserNotInTrip
)
from schema.payment_schema import * 
from schema.user_schema import UserLogued
from schema.trip_member_schema import TripMemberOut
from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/", tags=["payment"])


@router.post("/trip/{trip_id}/payment", response_model=PaymentSummary, status_code=status.HTTP_201_CREATED)
def create_payment(
    trip_id: int,
    data: PaymentCreate,
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
    member: TripMemberOut = Depends(get_trip_member)
): 
    return payment.create(session, user.user_id, trip_id, data)

@router.patch("/trip/{trip_id}/payment", response_model=PaymentSummary, status_code=status.HTTP_200_OK)
def update_payment(
    trip_id: int, 
    data: PaymentUpdate, 
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
    member: TripMemberOut = Depends(get_trip_member)
): 
    # Check if the user is the owner
    payment.check_creator(session, user.user_id, trip_id, data.payment_id) 

    #Update and return Payment
    return payment.update_payment(session, PaymentUpdate)

@router.get("trip/{trip_id}/payment/{payment_id}", response_model=PaymentSummary, status_code=status.HTTP_200_OK) 
def get_payment(
    trip_id: int, 
    payment_id: int, 
    user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session),
    member: TripMemberOut = Depends(get_trip_member)
): 
    return  payment.get_by_id(session, payment_id)

@router.get("trip/{trip_id}/payments", response_model=list[PaymentSummary], status_code=status.HTTP_200_OK)
def get_payments(
    trip_id: int, 
    user: UserLogued = Depends(get_current_user),
    session: Session = Depends(get_session),
    member: TripMemberOut = Depends(get_trip_member)
): 
    return payment.get_by_trip(session, trip_id)