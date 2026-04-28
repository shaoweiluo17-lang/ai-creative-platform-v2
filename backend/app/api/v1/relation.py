from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.relation import RelationOut, RelationCreate, RelationDelete
from app.services import relation_service as svc

router = APIRouter(prefix='/api/v1/relations', tags=['relations'], dependencies=[Depends(get_current_user)])


@router.get('/{source_type}/{source_id}', response_model=list[RelationOut])
def list_relations(source_type: str, source_id: int, db: Session = Depends(get_db)):
    return [RelationOut.model_validate(r) for r in svc.list_relations(db, source_type, source_id)]


@router.post('', response_model=RelationOut)
def bind(data: RelationCreate, db: Session = Depends(get_db)):
    return RelationOut.model_validate(svc.bind_relation(db, data))


@router.delete('/{source_type}/{source_id}')
def unbind(source_type: str, source_id: int, data: RelationDelete, db: Session = Depends(get_db)):
    svc.unbind_relation(db, source_type, source_id, data.target_type, data.target_id)
    return {'success': True}
