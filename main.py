from fastapi import FastAPI
from config import lifespan
from routers import router, auth_router

app = FastAPI(lifespan=lifespan)

app.include_router(router)
app.include_router(auth_router)