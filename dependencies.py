from fastapi import Request, Response, Depends, HTTPException
from fastapi_limiter.depends import RateLimiter
from starlette import status
from auth import token_verify
from auth import access_token_verify
from database import permissions, resources


LIMITERS = {
    "admin": RateLimiter(times=1000, seconds=60),
    "user": RateLimiter(times=20, seconds=60),
    "guest": RateLimiter(times=5, seconds=60),
}



def permission_dependency(required_permission:str):
    def role_checker(user=Depends(access_token_verify)):
        user_role = user.get('role')
        user_permissions = permissions.get(user_role, [])
        if required_permission not in user_permissions:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Not enough rights")
        return user
    return role_checker


def get_role_from_request(request: Request) -> str:
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        return "guest"
    try:
        payload = token_verify(token, "access")
        return payload.get("role", "guest")
    except Exception:
        return "guest"


def ownership_checker(action: str):
    async def checker(username: str, user=Depends(access_token_verify)):
        role = user.get("role")
        current_username = user.get("sub")
        resource = resources.get(username)
        if action == "create":
            if role == "admin" or current_username == username:
                return {"username":username}
            raise HTTPException(status_code=403, detail="You can create only your own resource")
        if not resource:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
        if action == "read":
            if role == "admin" or current_username == username or resource.get('is_public'):
                return resource
            raise HTTPException(status_code=403, detail="Access denied")
        if action in ['update', 'delete']:
            if role == "admin" or current_username == username:
                return resource
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail=f"Access denied. Only owner or admin can {action} this resource.")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return checker





async def dynamic_limiter(request: Request, response: Response):
    role = get_role_from_request(request)
    limiter = LIMITERS.get(role, LIMITERS["guest"])
    await limiter(request, response)

