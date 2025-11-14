"""Database models."""
from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from sqlalchemy import String


class InspectionRecord(SQLModel, table=True):
    """Inspection result record."""
    __tablename__ = "inspections"

    id: Optional[int] = Field(default=None, primary_key=True)
    ts: datetime = Field(default_factory=datetime.utcnow, index=True)
    sku: Optional[str] = Field(default=None, index=True)
    profile_id: Optional[str] = Field(default=None, index=True)
    result: str = Field(index=True)  # PASS | FAIL
    reasons: str = Field(sa_column=Column(String))  # JSON array as string
    mark_count: int
    latency_ms: float
    image_path: Optional[str] = None
    overlay_path: Optional[str] = None

    # Relationship
    marks: List["MarkRecord"] = Relationship(back_populates="inspection")


class MarkRecord(SQLModel, table=True):
    """Per-mark metrics record."""
    __tablename__ = "marks"

    id: Optional[int] = Field(default=None, primary_key=True)
    inspection_id: int = Field(foreign_key="inspections.id", index=True)
    color: str
    shape: str
    fill: float
    circ: float
    edge_cont: float
    overspray: float
    ring_cont: Optional[float] = None
    thickness_cov: Optional[float] = None
    bbox: str = Field(sa_column=Column(String))  # JSON array as string

    # Relationship
    inspection: InspectionRecord = Relationship(back_populates="marks")
