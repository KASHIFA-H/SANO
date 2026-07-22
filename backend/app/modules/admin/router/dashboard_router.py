"""
Dashboard Router
Endpoints under /api/v1/dashboard/

All roles:
  GET  /summary      → live dashboard stats (role-filtered)

Admin only:
  GET  /config       → get dashboard configuration
  PATCH /config      → update dashboard configuration
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db, require_admin
from app.modules.admin.schemas.dashboard_schemas import (
    DashboardConfigResponse,
    DashboardSummaryResponse,
    UpdateDashboardConfigRequest,
)
from app.modules.admin.services.dashboard_service import DashboardService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# GET /summary — all authenticated roles
# -------------------------------------------------------

@router.get(
    "/summary",
    response_model=SANOResponse[DashboardSummaryResponse],
    summary="Dashboard summary — live stats for the current user",
    tags=["Dashboard"],
)
async def get_dashboard_summary(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = DashboardService(db)
    summary = await service.get_summary(current_user)
    return SANOResponse.ok(
        data=summary,
        message="Dashboard summary retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# GET /config — admin only
# -------------------------------------------------------

@router.get(
    "/config",
    response_model=SANOResponse[DashboardConfigResponse],
    summary="Get dashboard configuration (admin only)",
    tags=["Dashboard"],
)
async def get_dashboard_config(
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = DashboardService(db)
    config = await service.get_config(current_user.id)
    return SANOResponse.ok(
        data=config,
        message="Dashboard configuration retrieved.",
        request_id=getattr(request.state, "request_id", None),
    )


# -------------------------------------------------------
# PATCH /config — admin only
# -------------------------------------------------------

@router.patch(
    "/config",
    response_model=SANOResponse[DashboardConfigResponse],
    summary="Update dashboard configuration (admin only)",
    tags=["Dashboard"],
)
async def update_dashboard_config(
    body: UpdateDashboardConfigRequest,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = DashboardService(db)
    config = await service.update_config(current_user.id, body)
    return SANOResponse.ok(
        data=config,
        message="Dashboard configuration updated.",
        request_id=getattr(request.state, "request_id", None),
    )
