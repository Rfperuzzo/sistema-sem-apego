# Arquitetura — Sistema Sem Apego

Sistema para organizar o Grupo Sem Apego (banda de pagode): agenda de shows e
ensaios, passagem de som, contas individuais com aprovação do produtor e
confirmação de presença.

## Visão geral

```
frontend/ (site HTML/JS) ──┐
                            ├──> backend/ (API FastAPI) ──> PostgreSQL
mobile_app/ (Flutter) ──────┘
```

Site e app usam a **mesma API** (`/api/...`) com login JWT (Bearer). O token do
site fica só na sessão do navegador (`sessionStorage`).

## Backend (`backend/app/`)

| Arquivo/pasta | Papel |
|---|---|
| `main.py` | Cria o app FastAPI, CORS e registra as rotas |
| `config.py` | Configuração por variáveis de ambiente / `.env` (JWT_SECRET obrigatório, 32+ caracteres) |
| `database.py` | Engine/sessão SQLAlchemy e `get_db` |
| `models/entities.py` | `User`, `Member`, `Event`, `Attendance` |
| `schemas.py` | Entrada/saída (Pydantic), incluindo a regra show × passagem de som |
| `security.py` | Hash de senha (argon2) e emissão de token JWT |
| `dependencies.py` | Usuário atual, autorização por perfil, integrante vinculado |
| `routes/auth.py` | Cadastro (pendente), login, `/auth/me` |
| `routes/admin.py` | Aprovar/recusar cadastros, listar/editar/desativar integrantes |
| `routes/events.py` | CRUD de eventos e confirmação de presença |
| `routes/dashboard.py` | Resumo: integrantes, próximo evento, contagem de presenças |
| `services/` | Helpers compartilhados (`user_out`, `event_or_404`) |
| `seed_admin.py` | Cria a conta do produtor (interativo) |
| `tests/` | Testes das regras centrais com SQLite em memória |

## Modelo de dados

- **User**: conta de acesso. `status`: `pending` → `approved` / `rejected` / `inactive`.
  `role`: `producer`, `artist` ou `musician` (definido na aprovação).
- **Member**: integrante da banda vinculado 1:1 ao User aprovado (artista/músico).
- **Event**: `show` (exige `soundcheck_time`) ou `rehearsal` (recusa passagem de som).
- **Attendance**: presença única por (evento, integrante) — garantido por
  `UniqueConstraint` e pela rota que cria ou atualiza o mesmo registro.
  `status`: `pending`, `going`, `unavailable`.

## Regras do V1 (preservadas)

1. Cadastro público nasce **pendente** e não consegue logar.
2. Só o **produtor** aprova/recusa e define o perfil (artista ou músico).
3. **Produtor e artista** criam/editam/excluem eventos e veem todas as presenças.
4. **Músico** consulta a agenda e altera só a própria confirmação.
5. Show exige horário de passagem de som; ensaio não usa.
6. Total de integrantes sem limite fixo.

## Limites conhecidos do V1

- Tabelas criadas na inicialização (`create_all`); **migrações (Alembic) ainda não** configuradas.
- Sem notificações, sem recuperação de senha, sem hospedagem/HTTPS prontos.
- Antes de publicar para a banda: JWT_SECRET forte, HTTPS/TLS, backup do banco.
- Frontend carrega Tailwind/fontes de CDN (precisa de internet).
- App Flutter ainda sem pastas de plataforma geradas (`flutter create . --platforms android`).
