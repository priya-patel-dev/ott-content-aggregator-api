
from fastapi import FastAPI

# Create FastAPI application
app = FastAPI(
    title="OTT Content Aggregator API",
    description="A unified API for discovering OTT movies and shows",
    version="1.0.0"
)


# Home endpoint
@app.get("/")
async def home() -> dict[str, str]:

    return {
        "message": "Welcome to OTT Content Aggregator API",
        "status": "Application is running"
    }


# Health check endpoint
@app.get("/health")
async def health_check() -> dict[str, str]:

    return {
        "status": "healthy"
    }

