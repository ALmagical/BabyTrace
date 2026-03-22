"""
BabyTrace Backend - FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.config import settings
from app.api import users, pregnancies, records, reminders
from app.db.session import engine
from app.db.base import Base
from app.services.scheduler import init_scheduler, shutdown_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables (for development only - use Alembic in production)
# Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BabyTrace API",
    description="API for BabyTrace Pregnancy Tracking App",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(pregnancies.router, prefix="/api/v1/pregnancies", tags=["pregnancies"])
app.include_router(records.router, prefix="/api/v1/records", tags=["records"])
app.include_router(reminders.router, tags=["reminders"])


@app.get("/")
async def root():
    return {"message": "Welcome to BabyTrace API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Initialize database and scheduler on startup"""
    logger.info("Starting BabyTrace API...")
    
    if settings.DEBUG:
        # Base.metadata.create_all(bind=engine)
        pass
    
    # Initialize scheduler
    init_scheduler()
    logger.info("Scheduler initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown scheduler on application close"""
    logger.info("Shutting down BabyTrace API...")
    shutdown_scheduler()
    logger.info("Scheduler shutdown complete")
