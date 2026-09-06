from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: Literal["ok"]
    database: str


class WebhookIngestResponse(BaseModel):
    received: bool = Field(..., description="Whether the webhook request was accepted.")
    event_type: str = Field(..., description="Clerk event type from the webhook payload.")
    action: Literal["created", "updated", "deleted", "ignored"] = Field(
        ...,
        description="Persistence action taken by the service.",
    )
    collection: Literal[
        "users", "organizations", "userOrganizationMemberships"
    ] | None = Field(
        default=None,
        description="MongoDB collection affected by the webhook.",
    )
    clerk_id: str | None = Field(
        default=None,
        description="Clerk user or organization id from the event data.",
    )
    message: str
