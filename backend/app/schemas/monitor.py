from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

class MonitorOverview(BaseModel):
    total_calls: int
    success_calls: int
    failed_calls: int
    success_rate: float
    avg_latency_ms: float
    p95_latency_ms: float

class TrendPoint(BaseModel):
    time: str
    total_calls: int
    avg_latency_ms: float

class TrendResponse(BaseModel):
    points: List[TrendPoint]

class CallLogItem(BaseModel):
    id: int
    request_id: str
    provider: str
    model_name: str
    agent_id: Optional[str]
    session_id: Optional[str]
    start_time: datetime
    end_time: Optional[datetime]
    latency_ms: Optional[float]
    status: str
    http_code: Optional[int]
    error_code: Optional[str]
    error_message: Optional[str]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    total_tokens: Optional[int]

    class Config:
        from_attributes = True

class CallLogPage(BaseModel):
    total: int
    items: List[CallLogItem]
