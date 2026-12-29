from sqlalchemy import create_engine, text
from app.core.config import get_settings
from sqlalchemy.orm import sessionmaker

settings = get_settings()

database_url = settings.database_url.get_secret_value().replace(
    "postgresql://", "postgresql+psycopg://", 1
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=3,
    max_overflow=2
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


if __name__ == "__main__":
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("Database connected:", result.scalar())