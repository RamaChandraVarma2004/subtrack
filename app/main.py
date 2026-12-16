from fastapi import FastAPI

from app.routers import auth
from app.routers import subscriptions

app = FastAPI(
    title = "SubTrack API",
    description = "API for managing personal subscriptions",
    version = "1.0.0"
)

app.include_router(auth.router)

app.include_router(subscriptions.router)