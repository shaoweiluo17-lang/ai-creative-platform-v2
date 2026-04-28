from datetime import datetime
from sqlalchemy import String, BigInteger, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class NovelOutline(Base):
    __tablename__ = 'novel_outline'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    novel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    world_setting: Mapped[str] = mapped_column(Text, nullable=True)
    character_design: Mapped[str] = mapped_column(Text, nullable=True)
    main_conflict: Mapped[str] = mapped_column(Text, nullable=True)
    volume_structure: Mapped[str] = mapped_column(Text, nullable=True)
    extra: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
