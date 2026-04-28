from sqlalchemy.orm import Session
from app.models.content_relation import ContentRelation
from app.schemas.relation import RelationCreate

def list_relations(db: Session, source_type: str, source_id: int) -> list[ContentRelation]:
    return db.query(ContentRelation).filter(
        ContentRelation.source_type == source_type,
        ContentRelation.source_id == source_id,
    ).all()

def bind_relation(db: Session, data: RelationCreate) -> ContentRelation:
    existing = db.query(ContentRelation).filter(
        ContentRelation.source_type == data.source_type,
        ContentRelation.source_id == data.source_id,
        ContentRelation.target_type == data.target_type,
        ContentRelation.target_id == data.target_id,
    ).first()
    if existing: return existing
    r = ContentRelation(**data.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

def unbind_relation(db: Session, source_type: str, source_id: int, target_type: str, target_id: int):
    db.query(ContentRelation).filter(
        ContentRelation.source_type == source_type,
        ContentRelation.source_id == source_id,
        ContentRelation.target_type == target_type,
        ContentRelation.target_id == target_id,
    ).delete()
    db.commit()
