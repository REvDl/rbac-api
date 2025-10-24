from fastapi import APIRouter, Depends, Request, HTTPException, status
from passlib.handlers.argon2 import argon2
from auth import create_access_token, auth_user
from database import fake_items, db, resources
from dependencies import permission_dependency, dynamic_limiter, ownership_checker
from models import Item, User, Role, ResourceData


router = APIRouter(prefix="/api/items", tags=["items"])
auth_router = APIRouter(tags=["auth"])
@router.post("/item", dependencies=[Depends(dynamic_limiter)])
async def create_item(item: Item, user = Depends(permission_dependency("create"))):
    fake_items.append(item.item)
    return {"created": item.item}

@router.put("/{item_id}", dependencies=[Depends(dynamic_limiter)])
async def update_item(item_id: int, new_name: str, user = Depends(permission_dependency("update"))):
    if item_id < 0 or item_id >= len(fake_items):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    fake_items[item_id] = new_name
    return {"updated": item_id, "new_name": new_name}

@router.delete("/{item_id}", dependencies=[Depends(dynamic_limiter)])
async def delete_item(item_id: int, user = Depends(permission_dependency("delete"))):
    if item_id < 0 or item_id >= len(fake_items):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return {"deleted": fake_items.pop(item_id)}

@router.post("/protected_resource/{username}",
             dependencies=[
                 Depends(permission_dependency("create")),
                 Depends(dynamic_limiter)
             ])
async def protected_resource_create(new_data:ResourceData,
                                    resource:dict=Depends(ownership_checker("create"))):
    username = resource["username"]
    resources[username] = {"content": new_data.content, "is_public":new_data.is_public}
    return {"message": f"Resource for {username} created", "content": resources[username]}



@router.get("/protected_resource/{username}", dependencies=[Depends(dynamic_limiter)])
async def protected_resource_read(resource:dict = Depends(ownership_checker("read")),
                             user = Depends(permission_dependency("read"))):
    return {"message": "This is protected resource", "resource": resource}



@router.put("/protected_resource/{username}",
             dependencies=[
                 Depends(permission_dependency("update")),
                 Depends(dynamic_limiter)
             ])
async def protected_resource_update(new_data:ResourceData,
                             resource:dict=Depends(ownership_checker("update"))):
    resource["content"] = new_data.content
    resource["is_public"] = new_data.is_public
    return {"message": f"Resource for {resource.get('username')} updated successfully", "content": resource["content"]}

@router.delete("/protected_resource/{username}",
                dependencies=[
                    Depends(permission_dependency("delete")),
                    Depends(dynamic_limiter)
               ])
async def protected_resource_delete(username:str,
                                    _ =Depends(ownership_checker("delete"))):
    delete_resource = resources.pop(username)
    return {"message": f"Resource for {username} delete successfully", "content":delete_resource["content"]}


@auth_router.post("/register")
def register(user: User):
    if user.username in db:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    if user.role not in Role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role for self-registration")
    if user.role not in [Role.USER, Role.GUEST]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Register with this role is not allowed")
    password_hash = argon2.hash(user.password)
    db[user.username] = {"password_hash": password_hash,
                         "role": user.role}
    return {"status": 200, "message": "New user created"}


@auth_router.post("/login")
def login(user: User, request: Request):
    role = auth_user(user)
    access_token = create_access_token({"sub": user.username}, role=role)
    return {"access_token": access_token}
