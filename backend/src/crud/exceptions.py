# General exceptions
class AppException(Exception): 
    """ General Exception for the  application """
    pass

class NotFoundError(AppException): 
    """ General not found error """

    resource: str = "resource"

    def __init__(self, resource_id):
        self.resource_id = resource_id
        super().__init__(f"{self.resource} con id={resource_id} no encontrado")

class CreateException(AppException): 
    resource: str = "resource"

    def __init__(self, value: str | None = None):
        detail = f" '{value}'" if value else "" 
        super().__init__(f"el {self.resource} {detail} ya existe en la db")

class ForbiddenException(AppException): 
    resource: str = "resource"

    def __init__(self, value):
        detail = f" '{value}'" if value else "" 
        super().__init__(f"el {self.resource} {detail}")


class DependencyError(AppException): 
    """ General dependency error """

    resource: str = "resource"

    def __init__(self, resource_id):
        self.resource_id = resource_id
        super().__init__(f"{self.resource} con id={resource_id} tiene dependencias")

# User Exceptions   
class EmailException(CreateException): 
    resouce = "User"
    def __init__(self, email: str): 
        self.email=email
        super().__init__(email)

class UserNameException(CreateException): 
    resource = "User"
    def __int__(self, user_name: str):
        super().__init__(user_name)

class UserNotFound(NotFoundError): 
    resource = "User"
    def __init__(self, user_id):
        super().__init__(user_id)

class UserHaveDependencyError(DependencyError): 
    resource = "User" 
    def __init__(self, resource_id):
        super().__init__(resource_id)

class InvalidCredentials(AppException): 
    def __init__(self, email: str | None = None, user_name: str | None = None):
        self.email = email 
        self.user_name = user_name
        
        if user_name is not None:
            super().__init__(f"El nombre de usuario y la contraseña no coinciden")
        elif email is not None:
            super().__init__(f"El email y la contraseña no coinciden") #Cambiar para añadir seguridad del email
        else: 
            super().__init__(f"No se ha proporcionado ni nombre de usuario ni contraseña")
    

# Trip Exceptions 
class TripDateCoherence(AppException): 
    def __init__(self, start_date, end_date): 
        self.startDate = start_date
        self.endDate = end_date
        super().__init__(f"La actividad no puede finalizar antes de comenzar, F.inicio: {start_date}, F.fin: {end_date}")

class HaveNoTrips(AppException): 
    def __init__(self, user):
        super().__init__(f"El usuario {user.user_name} no tiene viajes")

class TripNotFound(NotFoundError): 
    resource = "Trip"
    def __init__(self, resource_id):
        super().__init__(resource_id)

class TripHaveDependencyError(DependencyError): 
    resource = "Trip"
    def __init__(self, resource_id):
        super().__init__(resource_id)

class TripNotCreatorError(ForbiddenException): 
    resource = "Trip"
    def __init__(self, user_id):
        super().__init__(f"el {user_id}, no es el creador")

# TripMember Exception 
class TripMemberCreateException(CreateException): 
    resource = "trip_member_id"
    def __init__(self, value = None):
        super().__init__(value)

class TripMemberNotFound(NotFoundError): 
    resource = "TripMember"
    def __init__(self, trip_id,  user_id):
        super().__init__(f"{trip_id} user_id={user_id}")

class UserNotInTrip(NotFoundError): 
    resource = "TripMember"
    def __init__(self, user_id, trip_id):
        super().__init__(f"{user_id} no esta en el viaje {trip_id}")

# Payment exceptions
class PaymentInvalidFormat(AppException): 
    def __init__(self, msg: str):
        super().__init__(msg)

class PaymentHaveDependencyError(DependencyError): 
    resource = "Payment"
    def __init__(self, resource_id):
        super().__init__(resource_id)
    
class PaymentNotFound(NotFoundError): 
    resource = "Payment"
    def __init__(self, resource_id):
        super().__init__(resource_id)

class PaymentDifferentCreatorException(AppException): 
    resource = "Payment" 
    def __init__(self, user_id, payment_id):
        super().__init__(f"El usuario {user_id}, no es el creador del pago {payment_id}")

# PaymentSplit exceptions
class PaymentSplitCreateException(CreateException): 
    resource = "participante"
    def __init__(self, payment_id):
        super().__init__(f"del pago {payment_id}")

class PaymentSplitNotFound(NotFoundError): 
    resource = "PaymentSplit"
    def __init__(self, payment_id, user_id):
        super().__init__(f"{payment_id} user_id={user_id}")

class InconsistenceBalanceError(AppException): 
    def __init__(self, trip_id):
        super().__init__(f"Existe inconsistencias en el balance del viaje {trip_id}, revisen las cuentas")