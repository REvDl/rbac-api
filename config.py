from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter
from contextlib import asynccontextmanager
import redis.asyncio as aioredis
from pydantic_settings import SettingsConfigDict, BaseSettings


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = await aioredis.from_url("redis://localhost", encoding="utf-8", decode_responses=True)
    await FastAPILimiter.init(redis)
    yield
    await redis.close()




class Settings(BaseSettings):
    SECRET_KEY:str
    ALGORITHM:str
    DUMMY_HASH:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()