from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

is_sqlite = settings.database_url.startswith("sqlite")

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if is_sqlite else {},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_interaction_schema() -> None:
    inspector = inspect(engine)

    if "interactions" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("interactions")}
    column_definitions = {
        "interaction_time": "TIME",
        "interaction_type": "VARCHAR(100)",
        "attendees_names": "TEXT",
        "sentiment": "VARCHAR(20)",
    }

    with engine.begin() as connection:
        for column_name, column_type in column_definitions.items():
            if column_name not in existing_columns:
                connection.execute(
                    text(f"ALTER TABLE interactions ADD COLUMN {column_name} {column_type}")
                )


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
