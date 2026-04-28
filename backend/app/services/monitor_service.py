import json
from datetime import datetime, timedelta
from sqlalchemy import func, case
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.redis_client import get_redis_client
from app.models.ai_call_log import AiCallLog
from app.models.ai_call_agg import AiCallAggMinute
from app.schemas.monitor import MonitorOverview, TrendPoint


def get_overview(db: Session, start: datetime, end: datetime,
                 model_name: str = '', agent_id: str = '') -> MonitorOverview:
    cache_key = f'monitor:overview:{start.timestamp()}:{end.timestamp()}:{model_name}:{agent_id}'
    r = get_redis_client()
    cached = r.get(cache_key)
    if cached:
        d = json.loads(cached)
        return MonitorOverview(**d)

    q = db.query(AiCallLog).filter(AiCallLog.start_time >= start, AiCallLog.start_time < end)
    if model_name:
        q = q.filter(AiCallLog.model_name == model_name)
    if agent_id:
        q = q.filter(AiCallLog.agent_id == agent_id)

    total = q.count()
    success = q.filter(AiCallLog.status == 'success').count()
    failed = total - success

    avg_lat = db.query(func.avg(AiCallLog.latency_ms)).filter(
        AiCallLog.start_time >= start, AiCallLog.start_time < end,
        AiCallLog.latency_ms.isnot(None),
    )
    if model_name: avg_lat = avg_lat.filter(AiCallLog.model_name == model_name)
    if agent_id: avg_lat = avg_lat.filter(AiCallLog.agent_id == agent_id)
    avg_lat_val = avg_lat.scalar() or 0

    # P95: MySQL 8.0+ window function approach — fallback to approximate
    p95_val = 0.0
    try:
        rows = db.query(AiCallLog.latency_ms).filter(
            AiCallLog.start_time >= start, AiCallLog.start_time < end,
            AiCallLog.latency_ms.isnot(None),
            AiCallLog.status == 'success',
        ).order_by(AiCallLog.latency_ms).all()
        if rows and len(rows) > 20:
            idx = int(len(rows) * 0.95)
            p95_val = float(rows[idx].latency_ms or 0)
    except Exception:
        pass

    result = MonitorOverview(
        total_calls=total,
        success_calls=success,
        failed_calls=failed,
        success_rate=round(success / total * 100, 2) if total > 0 else 0,
        avg_latency_ms=round(float(avg_lat_val), 2),
        p95_latency_ms=round(p95_val, 2),
    )
    r.setex(cache_key, settings.MONITOR_CACHE_TTL, result.model_dump_json())
    return result


def get_trends(db: Session, start: datetime, end: datetime,
               model_name: str = '') -> list[TrendPoint]:
    q = db.query(
        AiCallAggMinute.bucket_time,
        func.sum(AiCallAggMinute.total_calls).label('total_calls'),
        func.avg(AiCallAggMinute.avg_latency_ms).label('avg_latency_ms'),
    ).filter(AiCallAggMinute.bucket_time >= start, AiCallAggMinute.bucket_time < end)
    if model_name:
        q = q.filter(AiCallAggMinute.model_name == model_name)
    rows = q.group_by(AiCallAggMinute.bucket_time).order_by(AiCallAggMinute.bucket_time).all()

    return [
        TrendPoint(time=str(r.bucket_time), total_calls=int(r.total_calls or 0),
                    avg_latency_ms=round(float(r.avg_latency_ms or 0), 2))
        for r in rows
    ]


def get_logs(db: Session, start: datetime, end: datetime,
             model_name: str = '', agent_id: str = '', status: str = '',
             page: int = 1, page_size: int = 20):
    q = db.query(AiCallLog).filter(AiCallLog.start_time >= start, AiCallLog.start_time < end)
    if model_name: q = q.filter(AiCallLog.model_name == model_name)
    if agent_id: q = q.filter(AiCallLog.agent_id == agent_id)
    if status: q = q.filter(AiCallLog.status == status)

    total = q.count()
    items = q.order_by(AiCallLog.start_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return total, items
