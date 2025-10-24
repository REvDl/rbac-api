from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer
from config import settings
from models import User, Role
from passlib.hash import argon2
from database import db
import datetime
import jwt


oauth2_scheme = HTTPBearer()
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
DUMMY_HASH = settings.DUMMY_HASH
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES


def auth_user(user:User) -> str:
    if not user.username or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user_data = db.get(user.username)
    stored_hash = user_data["password_hash"] if user_data else DUMMY_HASH
    is_valid = argon2.verify(user.password, stored_hash)
    if not user_data or not is_valid:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    role = user_data["role"]
    if role not in [r.value for r in Role]:
        raise HTTPException(status_code=403, detail="Invalid user role")
    return role


def create_access_token(data:dict, role:str):
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire, "type":"access", "role":role})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def token_verify(token:str, token_type:str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != token_type:
            raise HTTPException(status_code=401, detail=f"Not an {token_type} token")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="The token has expired")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")



def access_token_verify(credentials = Depends(oauth2_scheme)):
    token = credentials.credentials
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    return token_verify(token, "access")


