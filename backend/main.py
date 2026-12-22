from datetime import UTC, datetime, timedelta
import time

from fastapi import FastAPI, status, Depends
from starlette.exceptions import HTTPException
from pydantic import BaseModel
from typing import Annotated
from fastapi.middleware.cors import CORSMiddleware

from models.post import Post, SignalPost
from models.user import UserOut, UserIn
from utils import define_category_subcategory, get_tags, search_text, search_user
# Security packages
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

import secrets
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError

# To manipulate DB
from sqlmodel import Field, Session, SQLModel, create_engine, select

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(dependencies=[Depends(create_db_and_tables, scope="lifespan")])

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


post_db = []
user_db = []

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/get_post/", response_model=list[Post], status_code=status.HTTP_100_CONTINUE)
async def get_post(session: SessionDep):
    result = session.exec(select(Post))
    """for item in post_db:
        if item["publish"]:
            result.append(item)
        return result"""
    if result:
        return result
    else:
        raise HTTPException(status_code=100,
                            detail="No available post found",
                            headers={"X-Error": "No available post found"},
                            )


@app.get("/search_post/")
async def search_post(text_search: str):
    result = search_text(text_search, post_db)
    return result


@app.post("/create_post/", response_model=Post)
async def create_post(idea: Post, session: SessionDep):
    result = define_category_subcategory(idea.category, idea.subcategory)

    if len(post_db) == 0:
        idea.id = 1
    else:
        idea.id = len(post_db) + 1

    if result:
        pass
    else:
        return {"message": "Missing values"}

    if not idea.created_at and not idea.updated_at and not idea.tags:
        idea.created_at = str(datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        idea.updated_at = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))
        idea.tags = get_tags(idea.description)

    session.add(idea)
    session.commit()
    session.refresh(idea)
    # post_dict = idea.model_dump()
    # post_db.append(post_dict)
    return idea  # post_dict


@app.get("/get_post/{post_id}", response_model=Post)
async def get_single_post(post_id: int, session: SessionDep) -> Post:
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

    """for post in post_db:
        if post["id"] == post_id:
            return post
    else:
        return {"message": "No post found"}"""


@app.put("/update_post/{post_id}", response_model=Post)
async def update_post(post_id: int, post: Post, session: SessionDep):
    p_db = session.get(Post, post_id)
    if not p_db:
        raise HTTPException(status_code=404, detail="Post not found")
    hero_data = post.model_dump(exclude_unset=True)
    p_db.sqlmodel_update(hero_data)
    session.add(p_db)
    session.commit()
    session.refresh(p_db)
    return p_db

    """for p in post_db:
        if p["id"] == post_id:
            p["title"] = post.title
            p["description"] = post.description
            p["updated_at"] = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))
            return p
    else:
        return {"message": "post not found"}"""


@app.delete("/delete_post/{post_id}")
async def delete_post(post_id: int, session: SessionDep):
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    session.delete(post)
    session.commit()
    return {"ok": True}
    """for p in post_db:
        if p["id"] == post_id:
            post_db.remove(p)
            return {"message": "post removed"}

    else:
        return {"message": "post not found"}"""


@app.patch("/report_post/{post_id}")
async def report_post(post_id: int, s_post: SignalPost) -> Post:
    # stored_post_data = None
    s_post_dict = s_post.model_dump()
    for p in post_db:
        if post_id == p["id"]:
            p["signaled_post"].append(s_post_dict)
            return p


# User api
@app.post("/create_account/", response_model=UserOut)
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


@app.get("/accounts/")
async def get_accounts() -> list[UserOut]:
    return user_db


@app.delete("/delete_account/{user_id}")
async def delete_account(user_id: int):
    for user in user_db:
        if user["id"] == user_id:
            user_db.remove(user)
            return {"message": "account removed"}

    else:
        return {"message": "account not found"}


@app.put("/update_account/{user_id}")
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


@app.get("/get_account/{user_id}")
async def get_single_account(user_id: int) -> UserOut:
    for user in user_db:
        if user["id"] == user_id:
            return user
    else:
        raise HTTPException(status_code=404,
                            detail="Account not found",
                            headers={"X-Error": "User account does not exist"},
                            )


@app.get("/search_account/")
async def search_account(text_search: str) -> list[UserOut]:
    result = search_user(text_search, user_db)
    return result


# Security implementation

salt = secrets.token_bytes(16)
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


def get_user(db, username: str):
    for user in db:
        if user["username"].lower() == username.lower():
            return user


def authenticate_user(user_db, username: str, password: str):
    user = get_user(user_db, username)
    if not user:
        return False
    if not verify_password(password, user["password"]):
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


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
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
    user = get_user(user_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
        current_user: Annotated[UserOut, Depends(get_current_user)],
):
    if current_user["disabled"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@app.post("/token")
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


@app.get("/users/me/")
async def read_users_me(
        current_user: Annotated[UserOut, Depends(get_current_active_user)],
) -> UserOut:
    return current_user
