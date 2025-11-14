"""Pydantic schemas for API and data validation."""
from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, Field


class MarkMetrics(BaseModel):
    """Per-mark quality metrics."""
    color: Literal["yellow", "red"]
    shape: Literal["dot", "donut"]
    fill: float = Field(ge=0.0, le=1.0, description="Fill ratio (dot)")
    circ: float = Field(ge=0.0, le=1.0, description="Circularity")
    edge_cont: float = Field(ge=0.0, le=1.0, description="Edge continuity")
    overspray: float = Field(ge=0.0, le=1.0, description="Overspray ratio")
    ring_cont: Optional[float] = Field(None, ge=0.0, le=1.0, description="Ring continuity (donut)")
    thickness_cov: Optional[float] = Field(None, ge=0.0, description="Thickness CoV (donut)")
    bbox: List[int] = Field(description="[x, y, w, h]")


class InspectionResult(BaseModel):
    """Inspection result."""
    ts: datetime
    sku: Optional[str] = None
    profile_id: Optional[str] = None
    result: Literal["PASS", "FAIL"]
    reasons: List[str] = Field(default_factory=list)
    mark_count: int
    per_mark: List[MarkMetrics] = Field(default_factory=list)
    latency_ms: float
    image_path: Optional[str] = None
    overlay_path: Optional[str] = None


class InspectRequest(BaseModel):
    """Inspection request."""
    sku: Optional[str] = None
    profile_id: Optional[str] = None
    capture: bool = True
    image_b64: Optional[str] = None


class ProfileCreate(BaseModel):
    """Profile creation/update."""
    profile_id: str
    sku_regex: str
    description: str
    allowed_colors: List[Literal["yellow", "red"]]
    shapes: List[Literal["dot", "donut"]]
    count_min: int
    count_max: int
    allow_zero: bool
    thresholds: dict


class ProfileResponse(BaseModel):
    """Profile response."""
    profile_id: str
    sku_regex: str
    description: str
    allowed_colors: List[str]
    shapes: List[str]
    count_min: int
    count_max: int
    allow_zero: bool
    thresholds: dict


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    camera: str
    profiles_loaded: int
    config_hash: str


class StatsQuery(BaseModel):
    """Stats query parameters."""
    from_ts: Optional[datetime] = None
    to_ts: Optional[datetime] = None
    sku: Optional[str] = None
    result: Optional[Literal["PASS", "FAIL"]] = None


class StatsResponse(BaseModel):
    """Stats response."""
    total: int
    pass_count: int
    fail_count: int
    avg_latency_ms: float
    top_reasons: List[tuple[str, int]]
