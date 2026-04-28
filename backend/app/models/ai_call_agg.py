from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class AiCallAggMinute(Base):
    __tablename__ = 'ai_call_agg_minute'
    __table_args__ = (
        Index('idx_acam_bucket_time', 'bucket_time'),
        Index('idx_acam_model_bucket', 'model_name', 'bucket_time'),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    bucket_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default='')
    model_name: Mapped[str] = mapped_column(String(128), default='')
    agent_id: Mapped[str] = mapped_column(String(64), nullable=True)
    total_calls: Mapped[int] = mapped_column(Integer, default=0)
    success_calls: Mapped[int] = mapped_column(Integer, default=0)
    failed_calls: Mapped[int] = mapped_column(Integer, default=0)
    avg_latency_ms: Mapped[float | None] = mapped_column(nullable=True)
    p95_latency_ms: Mapped[float | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
