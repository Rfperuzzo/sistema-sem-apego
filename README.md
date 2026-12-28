# Grupo Sem Apego — Sistema da Banda

Sistema para organizar uma banda de pagode: calendário de shows e ensaios,
passagem de som, contas individuais com aprovação do produtor e confirmação
de presença dos integrantes.

## Estrutura

```
sistema-sem-apego/
├── backend/        API REST FastAPI + PostgreSQL (auth JWT, perfis, eventos, presença)
│   ├── app/        config, database, models, schemas, security, routes/, services/
│   └── tests/      testes das regras centrais (SQLite em memória)
├── frontend/       site responsivo (HTML/JS): login, cadastro, dashboard, integrantes
├── mobile_app/     app Flutter (login, agenda, confirmações, gestão de eventos)
├── database/       setup.sql (criação inicial do banco local)
├── docs/           arquitetura.md e como-rodar.md
├── docker-compose.yml   PostgreSQL + API + site com um comando
└── .github/workflows/   CI (testes do backend + sintaxe do frontend)
```

Site e app usam a mesma API. Contas recém-cadastradas ficam **pendentes** e só
entram depois que o produtor aprovar e atribuir o perfil de artista ou músico.
O produtor é criado localmente com `python -m app.seed_admin`.

## Como rodar (resumo)

Com Docker:

```bash
cp .env.example .env   # edite as senhas e o JWT_SECRET
docker compose up --build
docker compose exec api python -m app.seed_admin
```

Site em http://127.0.0.1:5500/login.html · API em http://127.0.0.1:8000/docs

Sem Docker (PostgreSQL + Python + Flutter manuais) e detalhes de perfis:
ver [docs/como-rodar.md](docs/como-rodar.md) e [docs/arquitetura.md](docs/arquitetura.md).

## Testes

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest tests -q
```

## Perfis e permissões

- **Produtor:** aprova cadastros, define perfil, gerencia integrantes e eventos, vê todas as presenças.
- **Artista:** cria, edita e exclui eventos e vê todas as presenças.
- **Músico:** consulta a agenda e altera somente a própria confirmação.

Shows exigem data, horário de início e passagem de som. Ensaios usam data e
horário de início. O total de integrantes não é limitado.

## Limites do V1

O banco cria as tabelas na inicialização; migrações ainda não foram
configuradas. Não há notificações, recuperação de senha, hospedagem ou HTTPS
prontos. Configure uma chave JWT forte e TLS antes de publicar para a banda.
