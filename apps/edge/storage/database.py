"""Database connection and initialization."""
from sqlmodel import SQLModel, create_engine, Session
from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

# Create engine
engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)


def init_db() -> None:
    """Initialize database tables."""
    SQLModel.metadata.create_all(engine)
    logger.info("Database initialized", extra={"url": settings.database_url})


def get_session():
    """Get database session."""
    with Session(engine) as session:
        yield session
