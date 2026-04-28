from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.novel import Novel
from app.models.novel_outline import NovelOutline
from app.models.novel_chapter import NovelChapter
from app.models.novel_chapter_version import NovelChapterVersion
from app.schemas.novel import NovelCreate, NovelUpdate, OutlineSave, ChapterCreate, ChapterUpdate

# ---- Novel CRUD ----
def list_novels(db: Session, page: int, page_size: int, status: str = '', keyword: str = ''):
    q = db.query(Novel)
    if status: q = q.filter(Novel.status == status)
    if keyword: q = q.filter(Novel.title.contains(keyword))
    total = q.count()
    items = q.order_by(Novel.updated_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return total, items

def get_novel(db: Session, novel_id: int) -> Novel:
    n = db.query(Novel).filter(Novel.id == novel_id).first()
    if not n: raise HTTPException(404, 'Novel not found')
    return n

def create_novel(db: Session, data: NovelCreate, user_id: int) -> Novel:
    n = Novel(**data.model_dump(), created_by=user_id)
    db.add(n)
    db.commit()
    db.refresh(n)
    return n

def update_novel(db: Session, novel_id: int, data: NovelUpdate) -> Novel:
    n = get_novel(db, novel_id)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(n, k, v)
    db.commit()
    db.refresh(n)
    return n

# ---- Outline ----
def get_outline(db: Session, novel_id: int) -> NovelOutline:
    o = db.query(NovelOutline).filter(NovelOutline.novel_id == novel_id).first()
    if not o:
        o = NovelOutline(novel_id=novel_id)
        db.add(o)
        db.commit()
        db.refresh(o)
    return o

def save_outline(db: Session, novel_id: int, data: OutlineSave) -> NovelOutline:
    o = db.query(NovelOutline).filter(NovelOutline.novel_id == novel_id).first()
    if not o:
        o = NovelOutline(novel_id=novel_id, **data.model_dump())
        db.add(o)
    else:
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(o, k, v)
    db.commit()
    db.refresh(o)
    return o

# ---- Chapters ----
def list_chapters(db: Session, novel_id: int) -> list[NovelChapter]:
    return db.query(NovelChapter).filter(NovelChapter.novel_id == novel_id).order_by(NovelChapter.chapter_no).all()

def get_chapter(db: Session, chapter_id: int) -> NovelChapter:
    c = db.query(NovelChapter).filter(NovelChapter.id == chapter_id).first()
    if not c: raise HTTPException(404, 'Chapter not found')
    return c

def create_chapter(db: Session, novel_id: int, data: ChapterCreate) -> NovelChapter:
    word_count = len(data.content or '')
    c = NovelChapter(novel_id=novel_id, chapter_no=data.chapter_no,
                     title=data.title, content=data.content,
                     word_count=word_count, status=data.status, current_version=1)
    db.add(c)
    db.flush()
    _save_version(db, c)
    db.commit()
    db.refresh(c)
    return c

def update_chapter(db: Session, chapter_id: int, data: ChapterUpdate) -> NovelChapter:
    c = get_chapter(db, chapter_id)
    changed = False
    if data.title is not None and data.title != c.title:
        c.title = data.title; changed = True
    if data.content is not None and data.content != c.content:
        c.content = data.content
        c.word_count = len(data.content or '')
        changed = True
    if data.status is not None:
        c.status = data.status; changed = True
    if changed:
        c.current_version += 1
        _save_version(db, c)
    db.commit()
    db.refresh(c)
    return c

def delete_chapter(db: Session, chapter_id: int):
    c = get_chapter(db, chapter_id)
    db.delete(c)
    db.commit()

# ---- Version History ----
def _save_version(db: Session, chapter: NovelChapter):
    v = NovelChapterVersion(
        chapter_id=chapter.id, version_no=chapter.current_version,
        title=chapter.title, content=chapter.content,
        word_count=chapter.word_count,
    )
    db.add(v)

def get_versions(db: Session, chapter_id: int) -> list[NovelChapterVersion]:
    return db.query(NovelChapterVersion).filter(
        NovelChapterVersion.chapter_id == chapter_id
    ).order_by(NovelChapterVersion.version_no.desc()).all()

def rollback_chapter(db: Session, chapter_id: int, version_id: int) -> NovelChapter:
    v = db.query(NovelChapterVersion).filter(NovelChapterVersion.id == version_id).first()
    if not v or v.chapter_id != chapter_id:
        raise HTTPException(404, 'Version not found')
    c = get_chapter(db, chapter_id)
    c.title = v.title
    c.content = v.content
    c.word_count = v.word_count
    c.current_version += 1
    _save_version(db, c)
    db.commit()
    db.refresh(c)
    return c
