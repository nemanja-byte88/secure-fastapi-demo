from pydantic import BaseModel, EmailStr, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password mora imati bar 8 karaktera")
        if not any(char.isdigit() for char in value):
            raise ValueError("Password mora sadržati bar jedan broj")
        if not any(char.isupper() for char in value):
            raise ValueError("Password mora sadržati bar jedno veliko slovo")
        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"