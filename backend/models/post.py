from pydantic import BaseModel, Field


class Post(BaseModel):
    id: int | None = None
    title: str = Field(default=None, title="The title of the post", max_length=100)
    description: str = Field(default=None, title="The description of the post", max_length=1000)
    category: str
    subcategory: str
    publish: bool = Field(default=False, title="The status of the post")
    created_at: str | None = None
    updated_at: str | None = None




