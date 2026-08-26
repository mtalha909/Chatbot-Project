"""
MongoDB connection, managed with FastAPI's lifespan.

Uses PyMongo's native async client (AsyncMongoClient), not Motor.
Motor was MongoDB's official async driver for years, but MongoDB
deprecated it in 2025 in favor of folding async support directly into
PyMongo itself — Motor is being phased out, so this avoids building on
something already on its way out.

The client is created once at app startup and reused for every
request (creating a new client per-request is a common and expensive
mistake — connections are pooled internally, so one client is enough
for the whole app's lifetime).
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from pymongo import AsyncMongoClient

from .config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()

    client = AsyncMongoClient(settings.mongodb_uri)
    db = client[settings.mongodb_db_name]

    # Every conversation lookup filters by user_id and sorts by recency,
    # so this index is what keeps that query fast as data grows.
    await db.conversations.create_index([("user_id", 1), ("updated_at", -1)])

    app.state.mongo_client = client
    app.state.db = db

    yield

    await client.close()


def get_db(request: Request):
    """FastAPI dependency — returns the shared database handle."""
    return request.app.state.db
