from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.db.mongo import (
    close_mongo_connection,
    connect_to_mongo,
    get_mongodb_database_name,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    client = await connect_to_mongo()
    app.state.mongodb_client = client
    app.state.mongodb = client[get_mongodb_database_name()]
    try:
        yield
    finally:
        await close_mongo_connection(client)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Clerk Webhook Service",
        version="0.1.0",
        description="Stores Clerk user and organization create/update events in MongoDB.",
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()
