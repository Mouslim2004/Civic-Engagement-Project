from fastapi import APIRouter, Depends, status
from models.user import UserOut, UserIn
from datetime import datetime, UTC, timedelta
import time
from utils import search_user
from typing import Annotated

from fastapi.exceptions import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from dependencies import Token, hashing_password, get_current_active_user, create_access_token, \
    authenticate_user, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()

user_db = []


@router.post("/create_account/", response_model=UserOut)
async def create_account(user: UserIn):
    if not user.created_at and not user.updated_at:
        user.created_at = str(datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        user.updated_at = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))

    if len(user_db) == 0:
        user.id = 1
    else:
        user.id = len(user_db) + 1

    hashed_pwd = hashing_password(user.password)
    user.password = hashed_pwd
    account = user.model_dump()
    user_db.append(account)
    return account


@router.get("/accounts/")
async def get_accounts() -> list[UserOut]:
    return user_db


@router.delete("/delete_account/{user_id}")
async def delete_account(user_id: int):
    for user in user_db:
        if user["id"] == user_id:
            user_db.remove(user)
            return {"message": "account removed"}

    else:
        return {"message": "account not found"}


@router.put("/update_account/{user_id}")
async def update_account(user_id: int, user: UserOut) -> UserOut:
    for account in user_db:
        if account["id"] == user_id:
            account["username"] = user.username
            account["first_name"] = user.first_name
            account["last_name"] = user.last_name
            account["phone"] = user.phone
            account["email"] = user.email
            if user.age or user.city:
                account["age"] = user.age
                account["city"] = user.city

            account["updated_at"] = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))
            return account

    else:
        raise HTTPException(status_code=404,
                            detail="Account not found",
                            headers={"X-Error": "User account does not exist"},
                            )


@router.get("/get_account/{user_id}")
async def get_single_account(user_id: int) -> UserOut:
    for user in user_db:
        if user["id"] == user_id:
            return user
    else:
        raise HTTPException(status_code=404,
                            detail="Account not found",
                            headers={"X-Error": "User account does not exist"},
                            )


@router.get("/search_account/")
async def search_account(text_search: str) -> list[UserOut]:
    result = search_user(text_search, user_db)
    return result


@router.post("/token")
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = authenticate_user(user_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@router.get("/users/me/")
async def read_users_me(
        current_user: Annotated[UserOut, Depends(get_current_active_user)],
) -> UserOut:
    return current_user


