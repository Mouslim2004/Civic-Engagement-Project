import datetime
import time

from fastapi import FastAPI, status
from starlette.exceptions import HTTPException

from models.post import Post, SignalPost
from models.user import UserOut, UserIn
from utils import define_category_subcategory, get_tags, search_text, hashing_password, search_user

app = FastAPI()

post_db = []
user_db = []


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/get_post/", status_code=status.HTTP_100_CONTINUE)
async def get_post():
    result = []
    for item in post_db:
        if item["publish"]:
            result.append(item)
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


@app.post("/create_post/")
async def create_post(idea: Post):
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
        idea.created_at = str(datetime.datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        idea.updated_at = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))
        idea.tags = get_tags(idea.description)

    post_dict = idea.model_dump()
    post_db.append(post_dict)
    return post_dict


@app.get("/get_post/{post_id}")
async def get_single_post(post_id: int):
    for post in post_db:
        if post["id"] == post_id:
            return post
    else:
        return {"message": "No post found"}


@app.put("/update_post/{post_id}")
async def update_post(post_id: int, post: Post):
    for p in post_db:
        if p["id"] == post_id:
            p["title"] = post.title
            p["description"] = post.description
            p["updated_at"] = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))
            return p
    else:
        return {"message": "post not found"}


@app.delete("/delete_post/{post_id}")
async def delete_post(post_id: int):
    for p in post_db:
        if p["id"] == post_id:
            post_db.remove(p)
            return {"message": "post removed"}

    else:
        return {"message": "post not found"}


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
        user.created_at = str(datetime.datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        user.updated_at = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))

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

            account["updated_at"] = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))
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





