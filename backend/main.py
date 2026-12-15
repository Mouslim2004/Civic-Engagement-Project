from fastapi import FastAPI
from models.post import Post
from utils import define_category_subcategory
import datetime, time

app = FastAPI()

post_db = []


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/get_post/")
async def get_post():
    return post_db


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

    if not idea.created_at and not idea.updated_at:
        idea.created_at = str(datetime.datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        idea.updated_at = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))

    post_dict = idea.model_dump()
    post_db.append(post_dict)
    return post_dict


@app.get("/get_post/{post_id}")
async def get_single_post(post_id: int):
    for post in post_db:
        if post["id"] == post_id:
            return post


@app.put("/update_post/{post_id}")
async def update_post(post_id: int, post: Post):
    for p in post_db:
        if p["id"] == post_id:
            p["title"] = post.title
            p["description"] = post.description
            p["updated_at"] = str(datetime.datetime.now(datetime.UTC).strftime('%Y/%m/%d %H:%M:%S'))
    return p


@app.delete("/delete_post/{post_id}")
async def delete_post(post_id: int):
    for p in post_db:
        if p["id"] == post_id:
            post_db.remove(p)
            return {"message": "post removed"}

    else:
        return {"message": "post not found"}
