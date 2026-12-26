import secrets

from fastapi import APIRouter, status, Depends
from models.post import Post, SignalPost
from database import SessionDep
from sqlmodel import select
from fastapi.exceptions import HTTPException
from utils import search_text, define_category_subcategory, get_tags
from datetime import datetime, UTC
from models.user import UserOut, UserIn
import time
from typing import Annotated
from dependencies import get_current_active_user


router = APIRouter()

post_db = []
user_db = []


@router.get("/get_post/", response_model=list[Post])
async def get_post(session: SessionDep):
    post = select(Post)
    result = session.exec(post)
    """for item in post_db:
        if item["publish"]:
            result.append(item)
        return result"""
    if result:
        return result


@router.get("/search_post/")
async def search_post(text_search: str, session: SessionDep):
    posts = session.exec(select(Post))
    result = search_text(text_search, posts)
    return result


@router.post("/create_post/", response_model=Post)
async def create_post(idea: Post, session: SessionDep,
                      current_user: Annotated[UserOut, Depends(get_current_active_user)]):
    if not current_user:
        raise HTTPException(status_code=404, detail="User not found")

    result = define_category_subcategory(idea.category, idea.subcategory)

    """if len(post_db) == 0:
        idea.id = 1
    else:
        idea.id = len(post_db) + 1"""

    if result:
        pass
    else:
        return {"message": "Missing values"}

    if not idea.created_at and not idea.updated_at and not idea.tags and not idea.link:
        idea.created_at = str(datetime.fromtimestamp(time.time()).strftime('%Y/%m/%d %H:%M:%S'))
        idea.updated_at = str(datetime.now(UTC).strftime('%Y/%m/%d %H:%M:%S'))
        idea.tags = get_tags(idea.description)
        idea.link = str(secrets.token_urlsafe(8))

    idea.userID = current_user.id
    session.add(idea)
    session.commit()
    session.refresh(idea)
    # post_dict = idea.model_dump()
    # post_db.append(post_dict)
    return idea  # post_dict


@router.get("/get_post/{post_id}", response_model=Post)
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


@router.put("/update_post/{post_id}", response_model=Post)
async def update_post(post_id: int, post: Post, session: SessionDep,
                      current_user: Annotated[UserOut, Depends(get_current_active_user)]):
    p_db = session.get(Post, post_id)
    if not p_db:
        raise HTTPException(status_code=404, detail="Post not found")

    if p_db.userID != current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized action")

    result = define_category_subcategory(post.category, post.subcategory)
    if result:
        pass
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category or Subcategory not found")

    post_data = post.model_dump(exclude_unset=True)
    p_db.sqlmodel_update(post_data)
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


@router.delete("/delete_post/{post_id}")
async def delete_post(post_id: int, session: SessionDep,
                      current_user: Annotated[UserOut, Depends(get_current_active_user)]):
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if post.userID != current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized action")

    session.delete(post)
    session.commit()
    return {"ok": True}
    """for p in post_db:
        if p["id"] == post_id:
            post_db.remove(p)
            return {"message": "post removed"}

    else:
        return {"message": "post not found"}"""


@router.patch("/report_post/{post_id}")
async def report_post(post_id: int, s_post: SignalPost, session: SessionDep,
                      current_user: Annotated[UserOut, Depends(get_current_active_user)]) -> Post:
    # stored_post_data = None
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

    p_db = session.get(Post, post_id)
    """if p_db.userID != current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")"""

    if not p_db:
        raise HTTPException(status_code=404, detail="Post not found")

    users = session.exec(select(UserIn))
    for user in users:
        if user.id == s_post.user_id:
            continue
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    s_post_dict = s_post.model_dump()
    current_reports = p_db.signaled_post or []
    p_db.signaled_post = [*current_reports, s_post_dict]
    # post_data = p_db.model_dump(exclude_unset=True)
    # p_db.sqlmodel_update(post_data)
    session.add(p_db)
    session.commit()
    session.refresh(p_db)
    return p_db

    """for p in post_db:
        if post_id == p["id"]:
            p["signaled_post"].append(s_post_dict)
            return p"""


@router.get("/like/{post_id}")
async def like_post(post_id: int, session: SessionDep,
                    current_user: Annotated[UserOut, Depends(get_current_active_user)]):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    current_likes = post.like or []

    if current_user.id in current_likes:
        post.like = [uid for uid in current_likes if uid != current_user.id]
    else:
        post.like = [*current_likes, current_user.id]

    session.add(post)
    session.commit()
    session.refresh(post)










