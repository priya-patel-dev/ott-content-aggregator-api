
from fastapi import FastAPI

from src.api.endpoints.health import router as health_router
from src.api.endpoints.auth import router as auth_router

app = FastAPI(
    title="OTT Content Aggregator API",
    description="A unified API for discovering OTT movies and shows",
    version="1.0.0"
)


@app.get("/")
async def home() -> dict[str, str]:

    return {
        "message": "Welcome to OTT Content Aggregator API"
    }


# Register health router
app.include_router(health_router)
app.include_router(auth_router)