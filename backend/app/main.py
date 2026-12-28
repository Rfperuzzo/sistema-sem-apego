from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.models import Attendance, Event, Member, User  # noqa: F401  (registra os modelos antes do create_all)
from app.routes import router


@asynccontextmanager
async def lifespan(_: FastAPI):
    # V1: as tabelas são criadas na inicialização. Migrações (Alembic) são o próximo passo.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Grupo Sem Apego API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
