from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import Member, User
from app.schemas import ApprovalIn, MemberUpdateIn, UserOut
from app.services.users import user_out

router = APIRouter(tags=["admin"])


@router.get("/admin/pending", response_model=list[UserOut])
def pending_users(db: Session = Depends(get_db), _: User = Depends(require_roles("producer"))):
    users = db.scalars(select(User).where(User.status == "pending").order_by(User.created_at)).all()
    return [user_out(user) for user in users]


@router.patch("/admin/users/{user_id}/approve", response_model=UserOut)
def approve_user(
    user_id: int,
    data: ApprovalIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("producer")),
):
    """Aprova o cadastro, define o perfil e cria o integrante vinculado."""
    user = db.get(User, user_id)
    if user is None or user.status != "pending":
        raise HTTPException(status_code=404, detail="Cadastro pendente não encontrado")
    user.role = data.role
    user.status = "approved"
    user.member = Member(full_name=user.full_name, phone=user.phone, instrument=user.instrument, role=data.role)
    db.commit()
    db.refresh(user)
    return user_out(user)


@router.patch("/admin/users/{user_id}/reject")
def reject_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles("producer"))):
    user = db.get(User, user_id)
    if user is None or user.status != "pending":
        raise HTTPException(status_code=404, detail="Cadastro pendente não encontrado")
    user.status = "rejected"
    db.commit()
    return {"message": "Cadastro recusado"}


@router.get("/members", response_model=list[UserOut])
def members(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    users = db.scalars(
        select(User)
        .options(selectinload(User.member))
        .where(User.status == "approved", User.role.in_(["artist", "musician"]))
        .order_by(User.full_name)
    ).all()
    return [user_out(user) for user in users if user.member and user.member.active]


@router.patch("/admin/members/{member_id}", response_model=UserOut)
def update_member(
    member_id: int,
    data: MemberUpdateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("producer")),
):
    member = db.get(Member, member_id)
    if member is None or not member.active:
        raise HTTPException(status_code=404, detail="Integrante não encontrado")
    member.full_name = data.full_name.strip()
    member.phone = data.phone.strip()
    member.instrument = (data.instrument or "").strip() or None
    member.role = data.role
    member.user.full_name = member.full_name
    member.user.phone = member.phone
    member.user.instrument = member.instrument
    member.user.role = data.role
    db.commit()
    db.refresh(member.user)
    return user_out(member.user)


@router.delete("/admin/members/{member_id}", status_code=204)
def deactivate_member(member_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles("producer"))):
    member = db.get(Member, member_id)
    if member is None or not member.active:
        raise HTTPException(status_code=404, detail="Integrante não encontrado")
    member.active = False
    member.user.status = "inactive"
    db.commit()
