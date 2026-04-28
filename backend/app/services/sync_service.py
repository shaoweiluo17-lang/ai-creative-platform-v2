"""同步服务 — 调度 QwenPaw 适配器，写入 MySQL"""
import asyncio
import logging
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.ai_call_log import AiCallLog
from app.models.ai_call_agg import AiCallAggMinute
from app.models.novel import Novel
from app.models.sync_task import SyncTask
from app.services.qwenpaw_adapter import QwenPawFileAdapter

logger = logging.getLogger(__name__)


def _make_adapter() -> QwenPawFileAdapter:
    return QwenPawFileAdapter(workspace_root=settings.QWENPAW_WORKSPACE_ROOT)


# ==================== 调用日志同步 ====================

def sync_call_logs(db: Session, task: SyncTask) -> SyncTask:
    """从 QwenPaw 文件系统同步调用日志到 MySQL"""
    adapter = _make_adapter()

    # 获取上次同步时间（避免重复）
    last_sync = db.query(SyncTask).filter(
        SyncTask.sync_type == 'call_log',
        SyncTask.status == 'success',
        SyncTask.id < task.id,
    ).order_by(SyncTask.id.desc()).first()

    since = last_sync.ended_at if last_sync else None

    try:
        logs = asyncio.run(adapter.fetch_call_logs(since=since))
        task.processed_count = len(logs)
        new_count = 0
        skipped_count = 0

        for log in logs:
            # 去重：按 request_id
            existing = db.query(AiCallLog).filter(
                AiCallLog.request_id == log['request_id']
            ).first()
            if existing:
                skipped_count += 1
                continue

            call = AiCallLog(**log)
            db.add(call)
            new_count += 1

            # 每 100 条 flush 一次
            if new_count % 100 == 0:
                db.flush()

        db.commit()
        task.success_count = new_count
        task.failed_count = skipped_count
        task.status = 'success'
        task.ended_at = datetime.now()
        task.extra = f'skipped {skipped_count} duplicates'

    except Exception as e:
        logger.exception('sync_call_logs error')
        task.status = 'failed'
        task.error_message = str(e)[:1000]
        task.ended_at = datetime.now()

    db.commit()
    db.refresh(task)
    return task


# ==================== 聚合表刷新 ====================

def refresh_aggregations(db: Session, task: SyncTask | None = None):
    """从 ai_call_log 刷新 ai_call_agg_minute 聚合表"""
    try:
        db.execute("""
            INSERT INTO ai_call_agg_minute
              (bucket_time, provider, model_name, agent_id,
               total_calls, success_calls, failed_calls,
               avg_latency_ms, p95_latency_ms)
            SELECT
              DATE_FORMAT(start_time, '%Y-%m-%d %H:%i:00') as bucket_time,
              provider, model_name, COALESCE(agent_id, ''),
              COUNT(*) as total_calls,
              SUM(CASE WHEN status='success' THEN 1 ELSE 0 END) as success_calls,
              SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END) as failed_calls,
              AVG(latency_ms) as avg_latency_ms,
              MAX(latency_ms) as p95_latency_ms
            FROM ai_call_log
            WHERE start_time >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
            GROUP BY bucket_time, provider, model_name, agent_id
            ON DUPLICATE KEY UPDATE
              total_calls = VALUES(total_calls),
              success_calls = VALUES(success_calls),
              failed_calls = VALUES(failed_calls),
              avg_latency_ms = VALUES(avg_latency_ms),
              p95_latency_ms = VALUES(p95_latency_ms)
        """)
        db.commit()
        if task:
            task.extra = (task.extra or '') + ' | agg refreshed'
            db.commit()
    except Exception as e:
        logger.exception('refresh_aggregations error')
        db.rollback()


# ==================== 小说同步 ====================

def sync_novels(db: Session, task: SyncTask) -> SyncTask:
    """从 QwenPaw writer 工作空间同步小说"""
    adapter = _make_adapter()
    try:
        novels = asyncio.run(adapter.fetch_novels())
        task.processed_count = len(novels)
        new_count = 0

        for n in novels:
            # 去重：按 source_task_id
            existing = db.query(Novel).filter(
                Novel.source_task_id == n['source_task_id']
            ).first()
            if existing:
                existing.title = n['title']
                existing.summary = n['summary']
                existing.word_count = n.get('word_count', 0)
                existing.updated_at = datetime.now()
                continue

            novel = Novel(
                source=n['source'],
                source_task_id=n['source_task_id'],
                title=n['title'],
                summary=n['summary'],
                category=n.get('category', ''),
                tags=n.get('tags', ''),
                status=n.get('status', 'draft'),
                created_by=None,
            )
            db.add(novel)
            new_count += 1

        db.commit()
        task.success_count = new_count
        task.status = 'success'
        task.ended_at = datetime.now()

    except Exception as e:
        logger.exception('sync_novels error')
        task.status = 'failed'
        task.error_message = str(e)[:1000]
        task.ended_at = datetime.now()

    db.commit()
    db.refresh(task)
    return task


# ==================== 调度入口 ====================

def run_sync_task(task_id: int):
    """后台执行同步任务"""
    db = SessionLocal()
    try:
        task = db.query(SyncTask).filter(SyncTask.id == task_id).first()
        if not task:
            return

        task.status = 'running'
        task.started_at = datetime.now()
        db.commit()

        if task.sync_type == 'call_log':
            sync_call_logs(db, task)
            refresh_aggregations(db, task)
        elif task.sync_type == 'novel':
            sync_novels(db, task)
        elif task.sync_type == 'full':
            sync_call_logs(db, task)
            refresh_aggregations(db, task)
            sync_novels(db, task)
        else:
            task.status = 'failed'
            task.error_message = f'Unknown sync_type: {task.sync_type}'
            db.commit()

    except Exception as e:
        logger.exception('run_sync_task error')
    finally:
        db.close()
