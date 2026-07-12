from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///freight_audit.db"


# connects to a SQLite database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# is used to interact with the database
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

#is the parent class for all database tables
Base = declarative_base()