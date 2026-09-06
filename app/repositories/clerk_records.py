from datetime import UTC, datetime
from typing import Any, Literal

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

CollectionName = Literal["users", "organizations", "userOrganizationMemberships"]


class ClerkRecordRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.database = database

    async def upsert_record(
        self,
        *,
        collection_name: CollectionName,
        clerk_id: str,
        data: dict[str, Any],
        event_type: str,
        instance_id: str,
        event_timestamp: int,
    ) -> tuple[str, dict[str, Any]]:
        now = datetime.now(UTC)
        collection = self.database[collection_name]

        existing = await collection.find_one({"clerk_id": clerk_id}, {"_id": 1})
        action = "updated" if existing else "created"

        document = await collection.find_one_and_update(
            {"clerk_id": clerk_id},
            {
                "$set": {
                    "clerk_id": clerk_id,
                    "object": data.get("object"),
                    "data": data,
                    "source_event_type": event_type,
                    "instance_id": instance_id,
                    "event_timestamp": event_timestamp,
                    "updated_at": now,
                },
                "$setOnInsert": {
                    "created_at": now,
                },
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return action, document

    async def delete_record(
        self,
        *,
        collection_name: CollectionName,
        clerk_id: str,
    ) -> bool:
        result = await self.database[collection_name].delete_one(
            {"clerk_id": clerk_id}
        )
        return result.deleted_count > 0
