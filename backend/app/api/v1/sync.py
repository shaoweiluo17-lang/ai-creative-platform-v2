from fastapi import APIRouter, Depends, Query, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.sync import SyncTaskOut, SyncTaskPage, SyncTriggerRequest, SyncTriggerResponse
from app.services import sync_service as svc
from app.models.sync_task import SyncTask

router = APIRouter(prefix='/api/v1/sync', tags=['sync'], dependencies=[Depends(get_current_user)])


@router.get('/tasks', response_model=SyncTaskPage)
def list_tasks(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    total, items = svc.list_tasks(db, page, page_size)
    return SyncTaskPage(total=total, items=[SyncTaskOut.model_validate(r) for r in items])


@router.post('/trigger', response_model=SyncTriggerResponse)
def trigger(req: SyncTriggerRequest, background: BackgroundTasks, db: Session = Depends(get_db)):
    """触发同步任务（后台异步执行）"""
    from datetime import datetime
    task = SyncTask(source=req.source, sync_type=req.sync_type, status='pending', started_at=datetime.now())
    db.add(task)
    db.commit()
    db.refresh(task)
    background.add_task(svc.run_sync_task, task.id)
    return SyncTriggerResponse(task_id=task.id, status='pending')


@router.get('/tasks/{task_id}', response_model=SyncTaskOut)
def task_detail(task_id: int, db: Session = Depends(get_db)):
    t = svc.get_task(db, task_id)
    if not t: raise HTTPException(404, 'Task not found')
    return SyncTaskOut.model_validate(t)


@router.post('/refresh-agg')
def refresh_agg(db: Session = Depends(get_db)):
    """手动刷新聚合表"""
    svc.refresh_aggregations(db)
    return {'success': True}
