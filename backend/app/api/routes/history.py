"""Endpoints de consultation de l'historique et des analytics."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_current_user, get_db
from backend.app.models import User
from backend.app.schemas.history import (
    AnalyticsOverview,
    HistoryPage,
    PlateSearchPage,
)
from backend.app.services.history_service import AnalyticsService, HistoryService

history_router = APIRouter(prefix="/history", tags=["historique"])
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@history_router.get("", response_model=HistoryPage)
def read_history(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> HistoryPage:
    """Retourne les médias chargés par l'utilisateur courant."""

    owner_id = None if user.role == "admin" else user.id
    items, total = HistoryService().list_history(session, owner_id, limit, offset)
    return HistoryPage(items=items, total=total, limit=limit, offset=offset)


@history_router.get("/search", response_model=PlateSearchPage)
def search_history(
    query: Annotated[str, Query(min_length=1, max_length=64)],
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PlateSearchPage:
    """Recherche une sous-chaîne de plaque dans le périmètre utilisateur."""

    owner_id = None if user.role == "admin" else user.id
    items, total = HistoryService().search(session, owner_id, query, limit, offset)
    return PlateSearchPage(
        items=items,
        total=total,
        query=query,
        limit=limit,
        offset=offset,
    )


@analytics_router.get("/overview", response_model=AnalyticsOverview)
def analytics_overview(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> AnalyticsOverview:
    """Retourne les agrégats accessibles au compte courant."""

    owner_id = None if user.role == "admin" else user.id
    return AnalyticsService().overview(session, owner_id)
