from pydantic import BaseModel, Field
from sqlmodel import SQLModel


class Post(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(title="The title of the post", max_length=100, min_length=10)  # examples=["Foo"]
    description: str = Field(title="The description of the post", max_length=1000, min_length=10)
    category: str
    subcategory: str
    publish: bool = Field(default=False, title="The status of the post")
    tags: list[str] = []
    signaled_post: list[dict] = []
    like: list[int] = []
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


class SignalPost(BaseModel):
    userID: int
    reason: str = Field(min_length=10)




