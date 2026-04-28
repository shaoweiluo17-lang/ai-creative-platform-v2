import csv
import io
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.db.session import get_db
from app.services.monitor_service import get_overview, get_trends, get_logs
from app.schemas.monitor import MonitorOverview, TrendResponse, CallLogPage, CallLogItem

router = APIRouter(prefix='/api/v1/monitor', tags=['monitor'], dependencies=[Depends(get_current_user)])


def _parse_time_range(hours: int = 24) -> tuple[datetime, datetime]:
    end = datetime.now()
    start = end - timedelta(hours=hours)
    return start, end


@router.get('/overview', response_model=MonitorOverview)
def overview(
    hours: int = Query(24, ge=1, le=720),
    model_name: str = Query(''),
    agent_id: str = Query(''),
    db: Session = Depends(get_db),
):
    start, end = _parse_time_range(hours)
    return get_overview(db, start, end, model_name, agent_id)


@router.get('/trends', response_model=TrendResponse)
def trends(
    hours: int = Query(24, ge=1, le=720),
    model_name: str = Query(''),
    db: Session = Depends(get_db),
):
    start, end = _parse_time_range(hours)
    pts = get_trends(db, start, end, model_name)
    return TrendResponse(points=pts)


@router.get('/logs', response_model=CallLogPage)
def logs(
    hours: int = Query(24, ge=1, le=720),
    model_name: str = Query(''),
    agent_id: str = Query(''),
    status: str = Query(''),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    start, end = _parse_time_range(hours)
    total, items = get_logs(db, start, end, model_name, agent_id, status, page, page_size)
    return CallLogPage(total=total, items=[CallLogItem.model_validate(r) for r in items])


@router.get('/logs/export')
def export_logs(
    hours: int = Query(24, ge=1, le=720),
    model_name: str = Query(''),
    agent_id: str = Query(''),
    status: str = Query(''),
    db: Session = Depends(get_db),
):
    start, end = _parse_time_range(hours)
    _, items = get_logs(db, start, end, model_name, agent_id, status, 1, 10000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['request_id', 'provider', 'model_name', 'agent_id', 'start_time', 'latency_ms', 'status', 'tokens'])
    for r in items:
        writer.writerow([r.request_id, r.provider, r.model_name, r.agent_id,
                         r.start_time, r.latency_ms, r.status, r.total_tokens])
    output.seek(0)
    return StreamingResponse(output, media_type='text/csv',
                             headers={'Content-Disposition': 'attachment; filename=call_logs.csv'})
