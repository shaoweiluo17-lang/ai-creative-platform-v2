from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class SyncTask(Base):
    __tablename__ = 'sync_task'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(32), default='qwenpaw')
    sync_type: Mapped[str] = mapped_column(String(32), default='call_log')
    status: Mapped[str] = mapped_column(String(20), default='pending')
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    processed_count: Mapped[int] = mapped_column(Integer, default=0)
    success_count: Mapped[int] = mapped_column(Integer, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    extra: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
