from pydantic import BaseModel
from sqlmodel import SQLModel, Field
from sqlalchemy import JSON, Column


class SignalPost(BaseModel):
    user_id: int
    reason: str = Field(min_length=10)


class Post(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(title="The title of the post", max_length=100, min_length=10)  # examples=["Foo"]
    description: str = Field(title="The description of the post", max_length=1000, min_length=10)
    category: str
    subcategory: str
    publish: bool = Field(default=False, title="The status of the post")
    tags: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    signaled_post: list[SignalPost] = Field(default_factory=list, sa_column=Column(JSON))
    like: list[int] = Field(default_factory=list, sa_column=Column(JSON))
    userID: int
    link: str | None = None
    created_at: str | None = None
    updated_at: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Foo",
                    "description": "A very nice Item",
                    "category": "Gouvernance et institutions publiques",
                    "subcategory": "Transparence et lutte contre la corruption",
                }
            ]
        }
    }






