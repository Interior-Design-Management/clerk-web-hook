from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.db.mongo import get_repository
from app.repositories.clerk_records import ClerkRecordRepository
from app.schemas.responses import HealthResponse, WebhookIngestResponse
from app.services.clerk_webhooks import ClerkWebhookService

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    return HealthResponse(status="ok", database=request.app.state.mongodb.name)


@router.post(
    "/webhooks/clerk",
    response_model=WebhookIngestResponse,
    status_code=status.HTTP_200_OK,
)
async def clerk_webhook(
    request: Request,
    repository: ClerkRecordRepository = Depends(get_repository),
) -> WebhookIngestResponse:
    body = await request.body()

    service = ClerkWebhookService(repository=repository)
    try:
        return await service.handle(body=body)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
