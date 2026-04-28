from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.novel import (
    NovelOut, NovelPage, NovelCreate, NovelUpdate,
    OutlineOut, OutlineSave,
    ChapterOut, ChapterCreate, ChapterUpdate, ChapterVersionOut,
)
from app.services import novel_service as svc

router = APIRouter(prefix='/api/v1/novels', tags=['novels'], dependencies=[Depends(get_current_user)])

# ---- Novel ----
@router.get('', response_model=NovelPage)
def list_novels(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                status: str = Query(''), keyword: str = Query(''), db: Session = Depends(get_db)):
    total, items = svc.list_novels(db, page, page_size, status, keyword)
    return NovelPage(total=total, items=[NovelOut.model_validate(r) for r in items])

@router.get('/{novel_id}', response_model=NovelOut)
def get_novel(novel_id: int, db: Session = Depends(get_db)):
    return NovelOut.model_validate(svc.get_novel(db, novel_id))

@router.post('', response_model=NovelOut)
def create_novel(data: NovelCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return NovelOut.model_validate(svc.create_novel(db, data, user.id))

@router.put('/{novel_id}', response_model=NovelOut)
def update_novel(novel_id: int, data: NovelUpdate, db: Session = Depends(get_db)):
    return NovelOut.model_validate(svc.update_novel(db, novel_id, data))

# ---- Outline ----
@router.get('/{novel_id}/outline', response_model=OutlineOut)
def get_outline(novel_id: int, db: Session = Depends(get_db)):
    return OutlineOut.model_validate(svc.get_outline(db, novel_id))

@router.put('/{novel_id}/outline', response_model=OutlineOut)
def save_outline(novel_id: int, data: OutlineSave, db: Session = Depends(get_db)):
    return OutlineOut.model_validate(svc.save_outline(db, novel_id, data))

# ---- Chapters ----
@router.get('/{novel_id}/chapters', response_model=list[ChapterOut])
def list_chapters(novel_id: int, db: Session = Depends(get_db)):
    return [ChapterOut.model_validate(c) for c in svc.list_chapters(db, novel_id)]

@router.post('/{novel_id}/chapters', response_model=ChapterOut)
def create_chapter(novel_id: int, data: ChapterCreate, db: Session = Depends(get_db)):
    return ChapterOut.model_validate(svc.create_chapter(db, novel_id, data))

@router.put('/{novel_id}/chapters/{chapter_id}', response_model=ChapterOut)
def update_chapter(novel_id: int, chapter_id: int, data: ChapterUpdate, db: Session = Depends(get_db)):
    c = svc.update_chapter(db, chapter_id, data)
    if c.novel_id != novel_id: from fastapi import HTTPException; raise HTTPException(404, 'Chapter not in this novel')
    return ChapterOut.model_validate(c)

@router.delete('/{novel_id}/chapters/{chapter_id}')
def delete_chapter(novel_id: int, chapter_id: int, db: Session = Depends(get_db)):
    c = svc.get_chapter(db, chapter_id)
    if c.novel_id != novel_id: from fastapi import HTTPException; raise HTTPException(404, 'Chapter not in this novel')
    svc.delete_chapter(db, chapter_id)
    return {'success': True}

# ---- Versions ----
@router.get('/{novel_id}/chapters/{chapter_id}/versions', response_model=list[ChapterVersionOut])
def get_versions(novel_id: int, chapter_id: int, db: Session = Depends(get_db)):
    return [ChapterVersionOut.model_validate(v) for v in svc.get_versions(db, chapter_id)]

@router.post('/{novel_id}/chapters/{chapter_id}/rollback/{version_id}', response_model=ChapterOut)
def rollback(novel_id: int, chapter_id: int, version_id: int, db: Session = Depends(get_db)):
    return ChapterOut.model_validate(svc.rollback_chapter(db, chapter_id, version_id))
