from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from core.database import init_db
from routers import chat_router, dashboard_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="BizAI Suite API",
    description="Unified AI Sales, Support & Customer Care Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router.router, prefix="/api/v1", tags=["Chat"])
app.include_router(dashboard_router.router, prefix="/api/v1", tags=["Dashboard"])

@app.get("/")
async def root():
    return {
        "name": "BizAI Suite",
        "status": "running",
        "version": "1.0.0",
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}