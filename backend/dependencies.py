from pydantic import BaseModel
import secrets
from pwdlib import PasswordHash
from datetime import datetime, UTC, timedelta
import jwt
from jwt.exceptions import InvalidTokenError
from typing import Annotated
from fastapi import Depends, status
from fastapi.exceptions import HTTPException
from models.user import UserOut, UserIn
from fastapi.security import OAuth2PasswordBearer
from database import SessionDep
from sqlmodel import select

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# salt = secrets.token_bytes(16)
ACCESS_TOKEN_EXPIRE_MINUTES = 30
password_hash = PasswordHash.recommended()
SECRET_KEY = secrets.token_hex(32)
ALGORITHM = "HS256"


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


def hashing_password(pwd):
    return password_hash.hash(pwd)


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_user(username: str, session: SessionDep):
    user_db = select(UserIn).where(UserIn.username == username)
    result = session.exec(user_db).first()
    return result
    """for user in db:
        if user["username"].lower() == username.lower():
            return user"""


def authenticate_user(username: str, password: str, session: SessionDep):
    # result = session.exec(select(UserIn))
    user = get_user(username, session)
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = get_user(username=token_data.username, session=session)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
        current_user: Annotated[UserOut, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user









