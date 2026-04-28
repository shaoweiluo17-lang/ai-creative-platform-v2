from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, Text, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class AiCallLog(Base):
    __tablename__ = 'ai_call_log'
    __table_args__ = (
        Index('idx_acl_start_time', 'start_time'),
        Index('idx_acl_model_time', 'model_name', 'start_time'),
        Index('idx_acl_status_time', 'status', 'start_time'),
        Index('idx_acl_agent_time', 'agent_id', 'start_time'),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    request_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default='')
    model_name: Mapped[str] = mapped_column(String(128), default='')
    agent_id: Mapped[str] = mapped_column(String(64), nullable=True)
    session_id: Mapped[str] = mapped_column(String(128), nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    latency_ms: Mapped[float | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String(16), default='success')
    http_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_code: Mapped[str] = mapped_column(String(64), nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    input_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
