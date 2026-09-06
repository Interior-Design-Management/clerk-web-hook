from typing import Any, Literal

from pydantic import BaseModel, Field


SupportedClerkEventType = Literal[
    "user.created",
    "user.updated",
    "organization.created",
    "organization.updated",
    "organizationMembership.created",
    "organizationMembership.deleted",
    "organizationMembership.updated",
]


class ClerkWebhookEvent(BaseModel):
    data: dict[str, Any]
    object: Literal["event"]
    type: str
    timestamp: int = Field(..., description="Unix timestamp in milliseconds.")
    instance_id: str
