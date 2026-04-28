from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, Text, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class NovelChapter(Base):
    __tablename__ = 'novel_chapter'
    __table_args__ = (Index('idx_nc_novel_chapter_no', 'novel_id', 'chapter_no'),)
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    novel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    chapter_no: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[str] = mapped_column(String(255), default='')
    content: Mapped[str] = mapped_column(Text, nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(32), default='draft')
    current_version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
