import secrets

from fastapi import APIRouter, Depends, status
from models.user import UserOut, UserIn
from models.post import Post
from datetime import datetime, UTC, timedelta
import time
from utils import search_user
from typing import Annotated

from database import SessionDep
from sqlmodel import select

from fastapi.exceptions import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from dependencies import Token, hashing_password, get_current_active_user, create_access_token, \
    authenticate_user, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()


@router.post("/create_account/", response_model=UserOut)
async def create_account(user: UserIn, session: SessionDep):

    if not user.created_at and not user.updated_at and not user.link_profile:
        user.created_at = str(datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        user.updated_at = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))
        user.link_profile = str(secrets.token_urlsafe(4))

    """if len(user_db) == 0:
        user.id = 1
    else:
        user.id = len(user_db) + 1"""

    hashed_pwd = hashing_password(user.password)
    user.password = hashed_pwd

    users = session.exec(select(UserIn))
    for userDB in users:
        if userDB.email == user.email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already used")
        elif userDB.username == user.username:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already used")

    session.add(user)
    session.commit()
    session.refresh(user)
    # account = user.model_dump()
    # user_db.append(account)
    return user


@router.get("/accounts/")
async def get_accounts(session: SessionDep,
                       current_user: Annotated[UserOut, Depends(get_current_active_user)]) -> list[UserOut]:
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    user_db = select(UserIn)
    result = session.exec(user_db)
    return result


@router.delete("/delete_account/{user_id}")
async def delete_account(user_id: int, session: SessionDep,
                         current_user: Annotated[UserOut, Depends(get_current_active_user)]):

    user = session.get(UserIn, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id != current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized action")

    post_db = session.exec(select(Post))
    for post in post_db:
        if post.userID == user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Cannot delete account with active post(s)")

    session.delete(user)
    session.commit()
    return {"ok": True}

    """for user in user_db:
        if user["id"] == user_id:
            user_db.remove(user)
            return {"message": "account removed"}

    else:
        return {"message": "account not found"}"""


@router.put("/update_account/{user_id}")
async def update_account(user_id: int, user: UserOut, session: SessionDep,
                         current_user: Annotated[UserOut, Depends(get_current_active_user)]) -> UserOut:

    user_db = session.get(UserIn, user_id)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found",
                            headers={"X-Error": "User account does not exist"},)

    if user_db.id != current_user["id"]:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized action")

    user_data = user.model_dump(exclude_unset=True)
    user_db.sqlmodel_update(user_data)
    session.add(user_db)
    session.commit()
    session.refresh(user_db)
    return user_db

    """for account in user_db:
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
                            )"""


@router.get("/get_account/{user_id}")
async def get_single_account(user_id: int, session: SessionDep) -> UserOut:
    user_db = session.get(UserIn, user_id)
    if not user_db:
        raise HTTPException(status_code=404,
                            detail="Account not found",
                            headers={"X-Error": "User account does not exist"},
                            )

    return user_db
    """for user in user_db:
        if user["id"] == user_id:
            return user
    else:
        raise HTTPException(status_code=404,
                            detail="Account not found",
                            headers={"X-Error": "User account does not exist"},
                            )"""


@router.get("/search_account/")
async def search_account(text_search: str, session: SessionDep) -> list[UserOut]:
    user_db = select(UserIn)
    result_user = session.exec(user_db)
    result = search_user(text_search, result_user)
    return result


@router.post("/token")
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        session: SessionDep
) -> Token:
    # user_db = select(UserIn)
    # result_user = session.exec(user_db)
    user = authenticate_user(form_data.username, form_data.password, session=session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@router.get("/users/me/")
async def read_users_me(
        current_user: Annotated[UserOut, Depends(get_current_active_user)],
) -> UserOut:
    return current_user


