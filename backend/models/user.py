from pydantic import BaseModel, Field, EmailStr
from sqlmodel import SQLModel


class BaseUser(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(min_length=3, max_length=15)
    first_name: str = Field(min_length=3, max_length=15)
    last_name: str = Field(min_length=3, max_length=15)
    email: EmailStr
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


class UserIn(BaseUser):
    password: str = Field(default=None, title="This is the paasword of the user", max_length=15)


class UserOut(BaseUser):
    pass




