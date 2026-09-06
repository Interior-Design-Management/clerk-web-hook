import json
from typing import Any

from app.repositories.clerk_records import CollectionName, ClerkRecordRepository
from app.schemas.responses import WebhookIngestResponse
from app.schemas.webhooks import ClerkWebhookEvent

EVENT_COLLECTION_MAP: dict[str, CollectionName] = {
    "user.created": "users",
    "user.updated": "users",
    "organization.created": "organizations",
    "organization.updated": "organizations",
    "organizationMembership.created": "userOrganizationMemberships",
    "organizationMembership.updated": "userOrganizationMemberships",
    "organizationMembership.deleted": "userOrganizationMemberships",
}


class ClerkWebhookService:
    def __init__(self, *, repository: ClerkRecordRepository) -> None:
        self.repository = repository

    async def handle(self, *, body: bytes) -> WebhookIngestResponse:
        payload = self._parse_payload(body=body)
        event = ClerkWebhookEvent.model_validate(payload)

        collection_name = EVENT_COLLECTION_MAP.get(event.type)
        if collection_name is None:
            return WebhookIngestResponse(
                received=True,
                event_type=event.type,
                action="ignored",
                message="Event type is not handled by this service.",
            )

        clerk_id = event.data.get("id")
        if not isinstance(clerk_id, str) or not clerk_id:
            raise ValueError("Webhook event data must include a non-empty Clerk id.")

        if event.type == "organizationMembership.deleted":
            await self.repository.delete_record(
                collection_name=collection_name,
                clerk_id=clerk_id,
            )
            return WebhookIngestResponse(
                received=True,
                event_type=event.type,
                action="deleted",
                collection=collection_name,
                clerk_id=clerk_id,
                message=f"{event.type} removed from {collection_name}.",
            )

        action, _ = await self.repository.upsert_record(
            collection_name=collection_name,
            clerk_id=clerk_id,
            data=event.data,
            event_type=event.type,
            instance_id=event.instance_id,
            event_timestamp=event.timestamp,
        )

        return WebhookIngestResponse(
            received=True,
            event_type=event.type,
            action=action,
            collection=collection_name,
            clerk_id=clerk_id,
            message=f"{event.type} stored in {collection_name}.",
        )

    def _parse_payload(self, *, body: bytes) -> dict[str, Any]:
        try:
            payload = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError("Webhook body must be valid JSON.") from exc

        if isinstance(payload, dict):
            return payload
        raise ValueError("Webhook JSON body must be an object.")
