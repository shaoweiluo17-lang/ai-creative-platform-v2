from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
from app.core.config import settings
from app.schemas.auth import LoginRequest, LoginResponse

router = APIRouter(prefix='/api/v1/auth', tags=['auth'])


def _ensure_default_user(db: Session):
    existing = db.query(User).filter(User.username == settings.DEFAULT_USERNAME).first()
    if not existing:
        db.add(User(username=settings.DEFAULT_USERNAME,
                     password_hash=hash_password(settings.DEFAULT_PASSWORD),
                     role='admin'))
        db.commit()


@router.post('/login', response_model=LoginResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    _ensure_default_user(db)
    user = db.query(User).filter(User.username == req.username, User.status == 1).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(401, 'Invalid username or password')
    token = create_access_token(user.id, user.username)
    return LoginResponse(access_token=token, username=user.username, role=user.role)
