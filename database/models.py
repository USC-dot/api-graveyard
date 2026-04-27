from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.sql import func
from database.db import Base


class Endpoint(Base):
    __tablename__ = "endpoints"

    id = Column(Integer, primary_key=True, index=True)

    # The route itself e.g. /api/users
    path = Column(String, nullable=False)

    # GET, POST, PUT, DELETE
    method = Column(String, nullable=False)

    # Which file it was found in
    source_file = Column(String)

    # How many times it appeared in logs
    call_count = Column(Integer, default=0)

    # Last time it was called (from logs)
    last_called = Column(DateTime, nullable=True)

    # "dead", "zombie", "alive"
    status = Column(String, default="unknown")

    # Estimated monthly cost to maintain
    estimated_cost = Column(Float, default=0.0)

    # When we scanned it
    scanned_at = Column(DateTime, server_default=func.now())