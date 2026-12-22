from sqlalchemy.exc import TimeoutError, OperationalError
from fastapi import Request, status
from fastapi.responses import JSONResponse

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


# General Error handler
def timeout_error_handler(request: Request, exc: TimeoutError): 
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
        content={"detail": "Servidor saturado, intentalo más tarde"}
    )

def operational_error_handler(request: Request, exc: OperationalError): 
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
        content={"detail": "Error, vuelva a intentarlo"}
    )

def value_error_handler(request: Request, exc: ValueError): 
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, 
        content={"detail": str(exc) }
    )

def forbidden_error_handler(resquest: Request, exc: ForbiddenException): 
    return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN, 
            content={"detail": str(exc)}
        )
    
def not_found_error_handler(request: Request, exc: NotFoundError): 
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, 
        content={"detail": str(exc)}
    )

def create_error_handler(request: Request, exc: CreateException): 
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT, 
        content={"detail": str(exc)}
    )

def dependency_error_handler(request: Request, exc: DependencyError): 
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": str(exc)}
    )


# User Error handler
def invalid_credentials_error_handler(request: Request, exc: InvalidCredentials): 
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        content={"detail": str(exc)}
    )


# Trip Error handler 
def coherence_date_error_handle(request: Request, exc: TripDateCoherence): 
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, 
        content={"detail": str(exc)}
    )

def have_no_trip_error_handler(request: Request, exc: HaveNoTrips): 
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, 
        content={"detail": str(exc)}
    )

# TripMember Error handler 


# Payment Error handler 
def difference_creator_error_handler(request: Request, exc: PaymentDifferentCreatorException):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": str(exc)}
    )

def payment_invalid_format_error_handler(request: Request, exc: PaymentInvalidFormat): 
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, 
        content={"detail": str(exc)}
    )