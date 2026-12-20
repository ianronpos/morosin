from typing import Annotated
from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from config import SECRET_KEY, ALGORITHM
import bcrypt
from schema.token_schema import Token
from schema.user_schema import CreateUserRequest, UserLogin, UserLogued
from database import get_session
from sqlalchemy.orm import Session
from sqlalchemy.exc import TimeoutError, OperationalError
from crud import user_crud
from crud.exceptions import InvalidCredentials
from datetime import timedelta, datetime
from jose import jwt, JWTError
import logging

logger = logging.getLogger(__name__)

def get_hash_password(password: str) -> str: 

    # Convert password String to bytes
    password_bytes = password.encode('utf-8')

    # Generate salt and hash 
    password_salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password_bytes, salt=password_salt)

    # Return hash password 
    return password_hash.decode('utf-8')

def check_password(password: str, password_hash: str) -> bool: 
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    

router = APIRouter(
    prefix="/api/auth", 
    tags=["auth"]
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def login(user: UserLogin, session: Session = Depends(get_session)): 
    # Get user
    if user.user_name is not None: 
        loged_user = user_crud.get_user(session, user_name=user.user_name)
    elif user.email is not None: 
        loged_user = user_crud.get_user(session, email=user.email)

    # checking password     
    if not check_password(user.password, loged_user.password): 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # Create JWT
    access_token_expire = timedelta(minutes=30)
    access_token = create_access_token(
        username=loged_user.user_name, 
        user_id=loged_user.user_id, 
        expires_delta=access_token_expire
    )

    return Token(access_token=access_token, token_type="bearer")

# Endpoint for OAuth2 Standars
@router.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    user = user_crud.get_user(session, user_name=form_data.username)
    
    if not user or not check_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        username=user.user_name,
        user_id=user.user_id,
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

def create_access_token(username: str, user_id: int, expires_delta: timedelta) -> str: 
    encode = {'sub': username, 'id': user_id }
    expires = datetime.now() + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)): 
    try: 
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')

        if username is None or user_id is None: 
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                detail="No se puede validar el usuario")
        return UserLogued(user_name=username, user_id=user_id)
    except JWTError: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail="No se puede validar el usuario")
