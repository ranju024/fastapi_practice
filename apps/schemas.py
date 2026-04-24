from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, Annotated


class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    # password: str

    class Config:
        from_attributes  = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

class PostCreate(PostBase):
    pass

class Post(PostBase): # response schema  
    id: int
    # title: str
    # content: str
    # published: bool
    created_at: datetime
    user_id: int
    owner: UserOut

    class Config:  # convert SQLAlchemy model to regular Pydantic Model
        from_attributes  = True



class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None


class Vote(BaseModel):
    post_id: int
    # dir: conint(ge=0, le=1)
    # >= 0 and <= 1; i.e. either 0 or 1
    dir: Annotated[int, Field(ge=0, le=1)] 

class PostOut(BaseModel):
    post: Post
    votes: int

    class Config:
        from_attributes = True