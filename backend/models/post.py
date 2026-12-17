from pydantic import BaseModel, Field


class Post(BaseModel):
    id: int | None = None
    title: str = Field(title="The title of the post", max_length=100, min_length=10)  # examples=["Foo"]
    description: str = Field(title="The description of the post", max_length=1000, min_length=10)
    category: str
    subcategory: str
    publish: bool = Field(default=False, title="The status of the post")
    tags: list[str] = []
    is_signaled: int = Field(default=0, title="The state of the post")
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





