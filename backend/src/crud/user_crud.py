from entities import User
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from .exceptions import EmailException, UserNameException, UserNotFound, InvalidCredentials, UserHaveDependencyError
from sqlalchemy.exc import IntegrityError
from schema.user_schema import UserUpdate



def create_user(session: Session, user_name: str, email: str, passwd: str) -> User: 
    user = User(user_name=user_name, email=email, password=passwd)
    try:
        session.add(user)
        session.commit()
        return user
    except IntegrityError as exc: 
        session.rollback()
        if "email" in str(exc.orig): 
            raise EmailException(email) from exc
        elif "user_name" in str(exc.orig): 
            raise UserNameException(user_name) from exc 
        else: 
            raise

def get_user_by_id(session: Session, user_id: int) -> User: 
    user = session.execute(select(User).where(User.user_id==user_id)).scalar_one_or_none()

    if user is None: 
        raise UserNotFound(user_id)
    else: 
        return user

# Revisar 
def get_user(session: Session, email: str | None = None, user_name: str | None = None) -> User: 

    if user_name is not None: 
        user = session.execute(select(User).where(User.user_name==user_name)).scalar_one_or_none()
    elif email is not None:
        user = session.execute(select(User).where(User.email==email)).scalar_one_or_none()
    
    if user is None: 
        raise InvalidCredentials(user_name=user_name, email=email)
    else:
        return user

def update_user(session: Session, data: UserUpdate, user_id: int) -> User: 
    # current_password solo sirve para autorizar el cambio, no se guarda
    values = data.model_dump(exclude_none=True, exclude={"current_password"})
    if not values: 
        return

    #Get user data
    user = session.get(User, user_id)

    # Check user is found
    if user is None: 
        raise UserNotFound(user_id)

    # Modify selected fields
    for name, value in values.items(): 
        setattr(user, name, value)

    try: 
        session.commit()
    except IntegrityError as exc: 
        session.rollback()
        if "email" in str(exc.orig): 
            raise EmailException(user.email) from exc
        elif "user_name" in str(exc.orig): 
            raise UserNameException(user.user_name) from exc 
    return user


def delete_user(session: Session, user_id: int) -> None: 
    try: 
        session.execute(delete(User).where(User.user_id==user_id))
        session.commit()    
    except IntegrityError: 
        raise UserHaveDependencyError(user_id)
