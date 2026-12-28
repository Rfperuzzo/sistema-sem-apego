from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import AuthOut, LoginIn, RegisterIn, UserOut
from app.security import create_access_token, hash_password, verify_password
from app.services.users import user_out

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    """Cadastro público: nasce pendente e só entra após aprovação do produtor."""
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        full_name=data.full_name.strip(),
        phone=data.phone.strip(),
        instrument=(data.instrument or "").strip() or None,
        status="pending",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Este usuário já está cadastrado")
    return {"message": "Cadastro enviado. Aguarde a aprovação do produtor."}


@router.post("/login", response_model=AuthOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos")
    if user.status == "pending":
        raise HTTPException(status_code=403, detail="Seu cadastro aguarda aprovação do produtor")
    if user.status != "approved":
        raise HTTPException(status_code=403, detail="Esta conta não está ativa")
    return AuthOut(access_token=create_access_token(user.id), user=user_out(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user_out(user)
