from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db

from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
async def health_check() -> dict[str, str]:

    return {
        "status": "healthy",
        "message": "OTT API is working"
    }

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
async def health_check() -> dict[str, str]:

    return {
        "status": "healthy",
        "message": "OTT API is working"
    }


@router.get("/database")
async def database_check(
    db: AsyncSession = Depends(get_db)
) -> dict[str, str]:

    try:
        await db.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "PostgreSQL"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

