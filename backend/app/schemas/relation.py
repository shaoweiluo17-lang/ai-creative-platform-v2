from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class RelationOut(BaseModel):
    id: int
    source_type: str
    source_id: int
    target_type: str
    target_id: int
    target_url: Optional[str]
    target_name: Optional[str]
    created_at: datetime
    class Config: from_attributes = True

class RelationCreate(BaseModel):
    source_type: str = 'chapter'
    source_id: int
    target_type: str = 'illustration'
    target_id: int
    target_url: Optional[str] = None
    target_name: Optional[str] = None

class RelationDelete(BaseModel):
    target_type: str
    target_id: int
