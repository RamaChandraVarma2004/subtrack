from fastapi import FastAPI
from app.routers import auth

app = FastAPI(
    title = "SubTrack API",
    description = "API for managing personal subscriptions",
    version = "1.0.0"
)

app.include_router(auth.router)