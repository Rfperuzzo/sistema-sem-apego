"""Cria a conta do produtor (única forma de nascer um produtor no V1).

Uso, dentro de backend/ com o .env preenchido:
    python -m app.seed_admin
"""

from getpass import getpass

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Attendance, Event, Member, User  # noqa: F401  (registra os modelos)
from app.security import hash_password


def main():
    username = input("Usuário do produtor: ").strip()
    if len(username) < 3:
        raise SystemExit("O usuário precisa ter pelo menos 3 caracteres.")
    password = getpass("Senha (mínimo 10 caracteres): ")
    if len(password) < 10:
        raise SystemExit("A senha precisa ter pelo menos 10 caracteres.")
    # Garante as tabelas mesmo se o seed rodar antes da API subir pela primeira vez.
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.username == username)):
            raise SystemExit("Esse usuário já existe.")
        db.add(
            User(
                username=username,
                password_hash=hash_password(password),
                full_name="Produtor",
                phone="",
                status="approved",
                role="producer",
            )
        )
        db.commit()
    print("Conta de produtor criada.")


if __name__ == "__main__":
    main()
