from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.core.database import get_db
from src.models.user import User
from src.schemas.common import MessageResponse
from src.schemas.title import TitleCreate, TitleResponse, TitleUpdate
from src.services.catalog_service import CatalogService, NotFoundError

router = APIRouter(
    prefix="/api/v1/titles",
    tags=["Titles"],
)


@router.get("/", response_model=list[TitleResponse])
async def list_titles(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[TitleResponse]:
    service = CatalogService(db)
    titles = await service.list_titles(limit=limit, offset=offset)
    return [TitleResponse.model_validate(t) for t in titles]


@router.get("/{title_id}", response_model=TitleResponse)
async def get_title(
    title_id: int,
    db: AsyncSession = Depends(get_db),
) -> TitleResponse:
    service = CatalogService(db)
    try:
        title = await service.get_title(title_id)
    except NotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
    return TitleResponse.model_validate(title)


@router.post(
    "/",
    response_model=TitleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_title(
    payload: TitleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> TitleResponse:
    service = CatalogService(db)
    try:
        title = await service.create_title(payload)
    except NotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
    return TitleResponse.model_validate(title)


@router.put("/{title_id}", response_model=TitleResponse)
async def update_title(
    title_id: int,
    payload: TitleUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> TitleResponse:
    service = CatalogService(db)
    try:
        title = await service.update_title(title_id, payload)
    except NotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
    return TitleResponse.model_validate(title)


@router.delete("/{title_id}", response_model=MessageResponse)
async def delete_title(
    title_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> MessageResponse:
    service = CatalogService(db)
    try:
        await service.delete_title(title_id)
    except NotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
    return MessageResponse(message=f"Title {title_id} deleted successfully")
