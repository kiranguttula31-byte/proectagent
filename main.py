from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.routes import router
from database.db import create_tables


def create_app(*, auto_create_schema: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
        if auto_create_schema:
            create_tables()
        yield

    app = FastAPI(
        title="AI Career Automation Agent",
        description=(
            "Review-first local tools for LinkedIn drafts, resume analysis, "
            "job matching, and application preparation."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()