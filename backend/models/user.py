from pydantic import BaseModel, Field, EmailStr


class BaseUser(BaseModel):
    id: int | None = None
    username: str = Field(min_length=3, max_length=15)
    first_name: str = Field(min_length=3, max_length=15)
    last_name: str = Field(min_length=3, max_length=15)
    phone: str = Field(min_length=7, max_length=15)
    email: EmailStr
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


class UserOut(BaseModel):
    id: int | None = None
    username: str
    first_name: str
    last_name: str
    phone: str
    email: EmailStr




