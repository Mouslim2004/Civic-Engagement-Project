from pydantic import BaseModel, EmailStr
from sqlmodel import SQLModel, Field


class BaseUser(SQLModel):
    username: str = Field(min_length=3, max_length=15, unique=True)
    first_name: str = Field(min_length=3, max_length=15)
    last_name: str = Field(min_length=3, max_length=15)
    email: EmailStr
    link_profile: str = Field(default=None, min_length=1)
    # For statistic purpose
    city: str | None = None
    date_of_birth: int | None = None
    gender: str | None = None

    # for security
    disabled: bool = Field(default=False)
    created_at: str | None = None
    updated_at: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "username": "urocy",
                    "first_name": "Mmadi",
                    "last_name": "Ali",
                    "phone": "377 27 85",
                    "email": "urocy@gmail.com",
                    "password": "urocy12"
                }
            ]
        }
    }


class UserIn(BaseUser, table=True):
    id: int | None = Field(default=None, primary_key=True)
    password: str = Field(default=None, title="This is the paasword of the user", max_length=15)


class UserOut(BaseUser):
    pass




