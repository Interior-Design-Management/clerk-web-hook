from collections.abc import AsyncIterator
import os

from fastapi import Request
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.repositories.clerk_records import ClerkRecordRepository

DEFAULT_DATABASE = "clerk_webhooks"


def get_mongodb_database_name() -> str:
    return os.getenv("MONGODB_DATABASE", DEFAULT_DATABASE)


async def connect_to_mongo() -> AsyncIOMotorClient:
    mongodb_uri = os.environ["MONGODB_URI"]
    client = AsyncIOMotorClient(mongodb_uri)
    database = client[get_mongodb_database_name()]
    await create_indexes(database)
    return client


async def create_indexes(database: AsyncIOMotorDatabase) -> None:
    await database.users.create_index("clerk_id", unique=True)
    await database.organizations.create_index("clerk_id", unique=True)
    await database.userOrganizationMemberships.create_index("clerk_id", unique=True)


async def close_mongo_connection(client: AsyncIOMotorClient) -> None:
    client.close()


async def get_repository(request: Request) -> AsyncIterator[ClerkRecordRepository]:
    database: AsyncIOMotorDatabase = request.app.state.mongodb
    yield ClerkRecordRepository(database=database)
