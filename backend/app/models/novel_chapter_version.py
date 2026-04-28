from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class NovelChapterVersion(Base):
    __tablename__ = 'novel_chapter_version'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    chapter_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1)
    title: Mapped[str] = mapped_column(String(255), default='')
    content: Mapped[str] = mapped_column(Text, nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
