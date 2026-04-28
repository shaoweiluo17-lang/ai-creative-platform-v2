from datetime import datetime
from sqlalchemy import String, BigInteger, DateTime, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class ContentRelation(Base):
    __tablename__ = 'content_relation'
    __table_args__ = (
        Index('idx_cr_source', 'source_type', 'source_id'),
        Index('idx_cr_target', 'target_type', 'target_id'),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_type: Mapped[str] = mapped_column(String(32), default='chapter')
    source_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    target_type: Mapped[str] = mapped_column(String(32), default='illustration')
    target_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    target_url: Mapped[str] = mapped_column(String(512), nullable=True)
    target_name: Mapped[str] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
