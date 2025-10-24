from pydantic import BaseModel
from enum import Enum

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = 'guest'

class User(BaseModel):
    username:str
    password:str
    role: Role


class Item(BaseModel):
    item: str


class ResourceData(BaseModel):
    content: str
    is_public: bool = False