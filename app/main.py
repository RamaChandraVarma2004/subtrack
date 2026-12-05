from fastapi import FastAPI

app = FastAPI(
    title = "SubTrack API",
    description = "API for managing personal subscriptions",
    version = "1.0.0"
)