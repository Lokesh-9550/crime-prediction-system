"""Database layer: SQLAlchemy engine, session and the Incident model.

Works with both MySQL (production / Docker, via PyMySQL) and SQLite (local dev
default and the in-memory test database). The engine is created lazily by
``init_engine`` so configuration can be resolved at app-creation time.
"""
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import declarative_base, scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

Base = declarative_base()

# A thread-local session registry. It is bound to a concrete engine inside
# ``init_engine``. Blueprints call ``get_session()`` and the Flask app removes
# the session on request teardown.
SessionLocal = scoped_session(
    sessionmaker(autoflush=False, autocommit=False, expire_on_commit=False, future=True)
)

engine = None


class Incident(Base):
    """A single crime incident record."""

    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # Free-text incident description (the NLP input to the model).
    description = Column(Text, nullable=False)
    # The reported / ground-truth category (may be null for ad-hoc predictions).
    category = Column(String(64), nullable=True)
    # The model's predicted category and its confidence in [0, 1].
    predicted_category = Column(String(64), nullable=True)
    confidence = Column(Float, nullable=True)
    # Structured metadata.
    location = Column(String(255), nullable=True)
    occurred_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        """Return a JSON-serialisable representation of the incident."""
        return {
            "id": self.id,
            "description": self.description,
            "category": self.category,
            "predicted_category": self.predicted_category,
            "confidence": self.confidence,
            "location": self.location,
            "occurred_at": self.occurred_at.isoformat() if self.occurred_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def init_engine(database_url):
    """Create the SQLAlchemy engine and (re)bind the session registry."""
    global engine

    # Drop any session bound to a previous engine (important for the test-suite,
    # which builds a fresh in-memory database for each test).
    SessionLocal.remove()

    connect_args = {}
    engine_kwargs = {"pool_pre_ping": True, "future": True}

    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        # For in-memory SQLite, a StaticPool keeps a single shared connection so
        # the schema and data survive across sessions within one engine.
        if ":memory:" in database_url or database_url in ("sqlite://", "sqlite:///"):
            engine_kwargs["poolclass"] = StaticPool

    engine = create_engine(database_url, connect_args=connect_args, **engine_kwargs)
    SessionLocal.configure(bind=engine)
    return engine


def init_db():
    """Create all tables. Requires ``init_engine`` to have been called first."""
    if engine is None:
        raise RuntimeError("init_engine() must be called before init_db().")
    Base.metadata.create_all(bind=engine)


def get_session():
    """Return the current thread-local session."""
    return SessionLocal()
