from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

class SyncTaskOut(BaseModel):
    id: int
    source: str
    sync_type: str
    status: str
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    processed_count: int
    success_count: int
    failed_count: int
    error_message: Optional[str]
    created_at: datetime
    class Config: from_attributes = True

class SyncTaskPage(BaseModel):
    total: int
    items: List[SyncTaskOut]

class SyncTriggerRequest(BaseModel):
    source: str = 'qwenpaw'
    sync_type: str = 'call_log'

class SyncTriggerResponse(BaseModel):
    task_id: int
    status: str
