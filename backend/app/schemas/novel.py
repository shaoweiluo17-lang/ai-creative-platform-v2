from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

class NovelOut(BaseModel):
    id: int
    source: str
    source_task_id: Optional[str]
    title: str
    summary: Optional[str]
    category: Optional[str]
    tags: Optional[str]
    status: str
    cover_url: Optional[str]
    created_at: datetime
    updated_at: datetime
    class Config: from_attributes = True

class NovelPage(BaseModel):
    total: int
    items: List[NovelOut]

class NovelCreate(BaseModel):
    source: str = 'manual'
    title: str
    summary: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    status: str = 'draft'

class NovelUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    status: Optional[str] = None

class OutlineOut(BaseModel):
    id: int
    novel_id: int
    world_setting: Optional[str]
    character_design: Optional[str]
    main_conflict: Optional[str]
    volume_structure: Optional[str]
    extra: Optional[str]
    class Config: from_attributes = True

class OutlineSave(BaseModel):
    world_setting: Optional[str] = None
    character_design: Optional[str] = None
    main_conflict: Optional[str] = None
    volume_structure: Optional[str] = None
    extra: Optional[str] = None

class ChapterOut(BaseModel):
    id: int
    novel_id: int
    chapter_no: int
    title: str
    content: Optional[str]
    word_count: int
    status: str
    current_version: int
    created_at: datetime
    updated_at: datetime
    class Config: from_attributes = True

class ChapterPage(BaseModel):
    total: int
    items: List[ChapterOut]

class ChapterCreate(BaseModel):
    chapter_no: int
    title: str = ''
    content: Optional[str] = None
    status: str = 'draft'

class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None

class ChapterVersionOut(BaseModel):
    id: int
    chapter_id: int
    version_no: int
    title: str
    content: Optional[str]
    word_count: int
    created_at: datetime
    class Config: from_attributes = True
