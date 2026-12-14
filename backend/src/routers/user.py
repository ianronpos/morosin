from fastapi import APIRouter, Depends, HTTPException, status
from crud import user_crud, trip_member_crud
from database import get_session
from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError
from crud.exceptions import InvalidCredentials, CreateException, UserNotFound
from schema.user_schema import UserOut, UserUpdate, CreateUserRequest, UserLogued, UserLogin
from schema.token_schema import Token
from .auth import get_hash_password, get_current_user, login
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/user", tags=["user"])

# TODO: Revisar que un usuario no puedo modificar valores como el username = None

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

@router.patch("/", response_model=UserOut, status_code=status.HTTP_200_OK)
def update_username(user_update: UserUpdate,
                    session: Session = Depends(get_session),
                    auth: UserLogued = Depends(get_current_user)
                    ): 
    
    user_update.password = get_hash_password(user_update.password) if user_update.password is not None else user_update.password

    # Modify her on values
    user_update.user_id = auth.user_id

    try: 
        user = user_crud.update_user(session, user_update)
        return user
    except CreateException: 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Campos no validos")
    except UserNotFound: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No se encontro al usuario a modificar")
    except IntegrityError: 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Existe un conflicto para borrar al usuario")

