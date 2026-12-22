from fastapi import FastAPI 
from sqlalchemy.exc import TimeoutError, OperationalError
from crud.exceptions import (
    NotFoundError,
    CreateException,
    DependencyError,
    ForbiddenException,
    InvalidCredentials,
    TripDateCoherence,
    HaveNoTrips,
    PaymentDifferentCreatorException,
    PaymentInvalidFormat,
)

from routers import user, auth, exceptions, trip, trip_member, payment, payment_split
from database import Base, engine 

def createdb(): 
    print("Create database...")
    Base.metadata.create_all(bind=engine)
    print("Database was succesfully created")

app = FastAPI()

# Global exception handler
app.add_exception_handler(TimeoutError, exceptions.timeout_error_handler)    
app.add_exception_handler(OperationalError, exceptions.operational_error_handler)
app.add_exception_handler(NotFoundError, exceptions.not_found_error_handler)
app.add_exception_handler(CreateException, exceptions.create_error_handler)
app.add_exception_handler(DependencyError, exceptions.dependency_error_handler)
app.add_exception_handler(ForbiddenException, exceptions.forbidden_error_handler)
app.add_exception_handler(ValueError, exceptions.value_error_handler)

#User exception handler
app.add_exception_handler(InvalidCredentials, exceptions.invalid_credentials_error_handler)

# Trip exception handler
app.add_exception_handler(TripDateCoherence, exceptions.coherence_date_error_handle)
app.add_exception_handler(HaveNoTrips, exceptions.have_no_trip_error_handler)

# TripMember exception handler

# Payment exception handler 
app.add_exception_handler(PaymentDifferentCreatorException, exceptions.difference_creator_error_handler)
app.add_exception_handler(PaymentInvalidFormat, exceptions.payment_invalid_format_error_handler)


app.include_router(user.router)
app.include_router(auth.router)
app.include_router(trip.router)
app.include_router(trip_member.router)
app.include_router(trip_member.protected)
app.include_router(payment.router)
app.include_router(payment_split.router)


if __name__ == '__main__': 
    createdb()
