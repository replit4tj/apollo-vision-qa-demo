"""API routes."""
import base64
from datetime import datetime
from pathlib import Path
from typing import Optional, List
import orjson
import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, WebSocket
from sqlmodel import Session, select, func
import asyncio

from core.schemas import (
    InspectRequest, InspectionResult, MarkMetrics,
    ProfileCreate, ProfileResponse, HealthResponse, StatsResponse
)
from storage.database import get_session
from storage.models import InspectionRecord, MarkRecord
from profiles.loader import profile_loader, Profile
from vision.analyzer import VisionAnalyzer
from vision.decision import DecisionEngine
from ocr.resolver import ocr_resolver
from mocks.camera import mock_camera
from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()

# Singletons
vision_analyzer = VisionAnalyzer()
decision_engine = DecisionEngine()

# Last result cache
last_result: Optional[InspectionResult] = None


@router.post("/inspect", response_model=InspectionResult)
async def inspect(
    request: InspectRequest,
    session: Session = Depends(get_session)
) -> InspectionResult:
    """Perform inspection."""
    global last_result

    try:
        # Get image
        if request.capture:
            image = mock_camera.capture()
            if image is None:
                raise HTTPException(status_code=500, detail="Camera capture failed")
        elif request.image_b64:
            # Decode base64
            image_data = base64.b64decode(request.image_b64)
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if image is None:
                raise HTTPException(status_code=400, detail="Invalid image data")
        else:
            raise HTTPException(status_code=400, detail="Must provide capture=true or image_b64")

        # Resolve profile
        sku = request.sku
        profile_id = request.profile_id

        if profile_id:
            profile = profile_loader.get_profile(profile_id)
        elif sku:
            profile = profile_loader.resolve_by_sku(sku)
            if profile:
                sku = sku
                profile_id = profile.profile_id
        else:
            # Try OCR
            sku, profile = ocr_resolver.resolve_profile(image)
            if profile:
                profile_id = profile.profile_id

        if not profile:
            # No profile found
            result = InspectionResult(
                ts=datetime.utcnow(),
                sku=sku,
                profile_id=None,
                result="FAIL",
                reasons=["spec_unknown"],
                mark_count=0,
                per_mark=[],
                latency_ms=0.0,
            )
            last_result = result
            return result

        # Analyze
        marks, latency = vision_analyzer.analyze_marks(image, profile)

        # Decide
        decision_result, reasons = decision_engine.evaluate(marks, profile)

        # Convert marks to schema
        per_mark = []
        for mark in marks:
            mark_metrics = MarkMetrics(
                color=mark.color,
                shape=mark.shape,
                fill=mark.metrics["fill"],
                circ=mark.metrics["circ"],
                edge_cont=mark.metrics["edge_cont"],
                overspray=mark.metrics["overspray"],
                ring_cont=mark.metrics.get("ring_cont"),
                thickness_cov=mark.metrics.get("thickness_cov"),
                bbox=list(mark.bbox)
            )
            per_mark.append(mark_metrics)

        # Save files
        ts_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        capture_dir = Path(settings.capture_dir)
        capture_dir.mkdir(parents=True, exist_ok=True)

        image_path = capture_dir / f"{ts_str}.png"
        cv2.imwrite(str(image_path), image)

        overlay = vision_analyzer.render_overlay(image, marks, reasons)
        overlay_dir = Path(settings.overlay_dir)
        overlay_dir.mkdir(parents=True, exist_ok=True)
        overlay_path = overlay_dir / f"{ts_str}_overlay.png"
        cv2.imwrite(str(overlay_path), overlay)

        # Create result
        result = InspectionResult(
            ts=datetime.utcnow(),
            sku=sku,
            profile_id=profile_id,
            result=decision_result,
            reasons=reasons,
            mark_count=len(marks),
            per_mark=per_mark,
            latency_ms=latency,
            image_path=str(image_path),
            overlay_path=str(overlay_path)
        )

        # Save to database
        inspection_record = InspectionRecord(
            ts=result.ts,
            sku=result.sku,
            profile_id=result.profile_id,
            result=result.result,
            reasons=orjson.dumps(result.reasons).decode("utf-8"),
            mark_count=result.mark_count,
            latency_ms=result.latency_ms,
            image_path=result.image_path,
            overlay_path=result.overlay_path
        )
        session.add(inspection_record)
        session.commit()
        session.refresh(inspection_record)

        # Save marks
        for mark_data in per_mark:
            mark_record = MarkRecord(
                inspection_id=inspection_record.id,
                color=mark_data.color,
                shape=mark_data.shape,
                fill=mark_data.fill,
                circ=mark_data.circ,
                edge_cont=mark_data.edge_cont,
                overspray=mark_data.overspray,
                ring_cont=mark_data.ring_cont,
                thickness_cov=mark_data.thickness_cov,
                bbox=orjson.dumps(mark_data.bbox).decode("utf-8")
            )
            session.add(mark_record)
        session.commit()

        # Send to PLC webhook
        if settings.plc_enabled and settings.plc_webhook_url:
            asyncio.create_task(send_to_plc(result))

        last_result = result
        return result

    except Exception as e:
        logger.error("Inspection failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))


async def send_to_plc(result: InspectionResult):
    """Send result to PLC webhook."""
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            await client.post(
                settings.plc_webhook_url,
                json=orjson.loads(result.model_dump_json()),
                timeout=5.0
            )
    except Exception as e:
        logger.error("Failed to send to PLC", extra={"error": str(e)})


@router.get("/last", response_model=InspectionResult)
async def get_last():
    """Get last inspection result."""
    if last_result is None:
        raise HTTPException(status_code=404, detail="No results yet")
    return last_result


@router.get("/profiles", response_model=List[ProfileResponse])
async def list_profiles():
    """List all profiles."""
    profiles = profile_loader.list_profiles()
    return [
        ProfileResponse(
            profile_id=p.profile_id,
            sku_regex=p.sku_regex,
            description=p.description,
            allowed_colors=p.allowed_colors,
            shapes=p.shapes,
            count_min=p.count_min,
            count_max=p.count_max,
            allow_zero=p.allow_zero,
            thresholds=p.thresholds
        )
        for p in profiles
    ]


@router.get("/profiles/{profile_id}", response_model=ProfileResponse)
async def get_profile(profile_id: str):
    """Get profile by ID."""
    profile = profile_loader.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    return ProfileResponse(
        profile_id=profile.profile_id,
        sku_regex=profile.sku_regex,
        description=profile.description,
        allowed_colors=profile.allowed_colors,
        shapes=profile.shapes,
        count_min=profile.count_min,
        count_max=profile.count_max,
        allow_zero=profile.allow_zero,
        thresholds=profile.thresholds
    )


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    from_ts: Optional[str] = None,
    to_ts: Optional[str] = None,
    sku: Optional[str] = None,
    result: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Get statistics."""
    query = select(InspectionRecord)

    if from_ts:
        query = query.where(InspectionRecord.ts >= datetime.fromisoformat(from_ts))
    if to_ts:
        query = query.where(InspectionRecord.ts <= datetime.fromisoformat(to_ts))
    if sku:
        query = query.where(InspectionRecord.sku == sku)
    if result:
        query = query.where(InspectionRecord.result == result)

    results = session.exec(query).all()

    total = len(results)
    pass_count = sum(1 for r in results if r.result == "PASS")
    fail_count = total - pass_count
    avg_latency = sum(r.latency_ms for r in results) / total if total > 0 else 0.0

    # Top reasons
    reason_counts = {}
    for r in results:
        reasons = orjson.loads(r.reasons)
        for reason in reasons:
            reason_counts[reason] = reason_counts.get(reason, 0) + 1

    top_reasons = sorted(reason_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    return StatsResponse(
        total=total,
        pass_count=pass_count,
        fail_count=fail_count,
        avg_latency_ms=avg_latency,
        top_reasons=top_reasons
    )


@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check."""
    camera_status = mock_camera.get_status()

    return HealthResponse(
        status="healthy",
        camera=camera_status["type"],
        profiles_loaded=len(profile_loader.profiles),
        config_hash=profile_loader.get_hash()
    )


@router.websocket("/ws/preview")
async def websocket_preview(websocket: WebSocket):
    """WebSocket for live preview."""
    await websocket.accept()

    try:
        while True:
            # Capture frame
            image = mock_camera.capture()
            if image is not None:
                # Encode as JPEG
                _, buffer = cv2.imencode('.jpg', image)
                jpg_bytes = buffer.tobytes()

                # Send as base64
                b64 = base64.b64encode(jpg_bytes).decode('utf-8')
                await websocket.send_json({"type": "frame", "data": b64})

            await asyncio.sleep(1.0 / 10)  # 10 FPS

    except Exception as e:
        logger.error("WebSocket error", extra={"error": str(e)})
    finally:
        await websocket.close()
