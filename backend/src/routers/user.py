from fastapi import APIRouter, Depends, HTTPException, status
from database import get_session
from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError
import logging

from crud import user_crud, trip_member_crud
from crud.exceptions import CreateException, UserNotFound
from schema.user_schema import UserOut, UserUpdate, CreateUserRequest, UserLogued, UserLogin
from schema.token_schema import Token
from .auth import get_hash_password, get_current_user, login, check_password

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/user", tags=["user"])

@router.get("/me", response_model=UserOut, status_code=status.HTTP_200_OK)
def get_user(
    logged_user: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session)
): 
    user = user_crud.get_user_by_id(session, user_id=logged_user.user_id)
    return user
   

@router.get("/{user_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
def read_user(
    user_id: int,
    current: UserLogued = Depends(get_current_user), 
    session: Session = Depends(get_session)
): 
 
    if not trip_member_crud.share_a_trip(session, user_id, current.user_id): 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No se puede acceder a ese usuario")

    user = user_crud.get_user_by_id(session, user_id)
    return user


@router.post("/", response_model=Token, status_code=status.HTTP_201_CREATED)
def create_user(user: CreateUserRequest, session: Session = Depends(get_session)): 
    passw = get_hash_password(user.password)

    try:
        create_user = user_crud.create_user(session, user.user_name, user.email, passw)        
    except CreateException: 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Campos no validos")

    try: 
        login_user = UserLogin(user_name=create_user.user_name, 
                               password=user.password)
        token = login(login_user, session)
        return token
    except HTTPException: 
        raise

@router.patch("/me", response_model=UserOut, status_code=status.HTTP_200_OK)
def update_username(data: UserUpdate,
                    session: Session = Depends(get_session),
                    auth: UserLogued =   Depends(get_current_user)
                    ): 

    user = user_crud.get_user_by_id(session, auth.user_id)

    # Check the user know the password
    if not check_password(data.current_password, user.password): 
        raise HTTPException(status_code=403, detail="La contraseña no es correcta")


    data.password = get_hash_password(data.password) if data.password is not None else data.password

    try: 
        user = user_crud.update_user(session, data, auth.user_id)
        return user
    except IntegrityError: 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Existe un conflicto para upgradear al usuario")

