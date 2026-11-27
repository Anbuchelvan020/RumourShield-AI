import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import Base, SessionLocal, engine
from .routers import admin, auth, claims
from .seed import seed_demo, seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_if_empty(db)
        if os.getenv("SEED_DEMO", "false").lower() == "true":
            seed_demo(db)
    yield


app = FastAPI(title="RumourShield AI", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(claims.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
