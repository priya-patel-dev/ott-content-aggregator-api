from fastapi import FastAPI

from src.api.endpoints.auth import router as auth_router
from src.api.endpoints.genres import router as genres_router
from src.api.endpoints.health import router as health_router
from src.api.endpoints.platforms import router as platforms_router
from src.api.endpoints.titles import router as titles_router
from src.core.settings import settings
from src.schemas.common import RootResponse

app = FastAPI(
    title=settings.APP_NAME,
    description="A unified async API for discovering OTT movies and shows across streaming platforms",
    version=settings.APP_VERSION,
)


@app.get("/", response_model=RootResponse, tags=["Root"])
async def home() -> RootResponse:
    return RootResponse(
        message="Welcome to OTT Content Aggregator API",
        version=settings.APP_VERSION,
        docs_url="/docs",
    )


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(genres_router)
app.include_router(platforms_router)
app.include_router(titles_router)
