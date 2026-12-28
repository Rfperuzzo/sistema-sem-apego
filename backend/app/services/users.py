from app.models import User
from app.schemas import UserOut


def user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        instrument=user.instrument,
        status=user.status,
        role=user.role,
        member_id=user.member.id if user.member else None,
    )
