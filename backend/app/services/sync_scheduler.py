"""后台定时调度器"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.db.session import SessionLocal
from app.models.sync_task import SyncTask
from app.services.sync_service import run_sync_task

logger = logging.getLogger(__name__)
_scheduler: BackgroundScheduler | None = None


def _auto_sync():
    """自动同步：创建任务并后台执行"""
    db = SessionLocal()
    try:
        task = SyncTask(source='qwenpaw', sync_type='call_log', status='pending')
        db.add(task)
        db.commit()
        db.refresh(task)
        run_sync_task(task.id)
    except Exception:
        logger.exception('auto_sync error')
    finally:
        db.close()


def start_scheduler():
    global _scheduler
    if _scheduler is not None:
        return
    _scheduler = BackgroundScheduler(timezone='Asia/Shanghai')
    _scheduler.add_job(
        _auto_sync,
        trigger=IntervalTrigger(minutes=10),
        id='auto_sync_call_logs',
        replace_existing=True,
    )
    _scheduler.start()
    logger.info('sync scheduler started (interval: 10min)')


def stop_scheduler():
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
