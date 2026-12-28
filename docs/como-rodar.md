# Como rodar — Sistema Sem Apego

## Opção 1: Docker Compose (recomendado)

Pré-requisito: Docker com Compose.

```bash
cp .env.example .env        # edite POSTGRES_PASSWORD e JWT_SECRET
docker compose up --build   # PostgreSQL + API (:8000) + site (:5500)
docker compose exec api python -m app.seed_admin   # cria o produtor (uma vez)
```

- Site: http://127.0.0.1:5500/login.html
- API/docs: http://127.0.0.1:8000/docs
- Saúde: http://127.0.0.1:8000/health

## Opção 2: Manual (Windows/PowerShell, como no V1 original)

1. Instale o PostgreSQL e rode `database/setup.sql` como superusuário,
   trocando a senha de desenvolvimento.
2. API:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # edite DATABASE_URL e JWT_SECRET (32+ caracteres)
python -m app.seed_admin      # cria o produtor
uvicorn app.main:app --reload --host 0.0.0.0
```

3. Site, em outro terminal na raiz:

```powershell
py -m http.server 5500 --directory frontend
```

Abra http://127.0.0.1:5500/login.html.

## App Flutter

```powershell
cd mobile_app
flutter create . --platforms android   # gera as pastas de plataforma (uma vez)
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api
```

`10.0.2.2` é o computador anfitrião no emulador Android. Em aparelho físico,
use o IP local do computador. HTTP sem TLS só em desenvolvimento; em produção, HTTPS.

## Testes

Não precisam de PostgreSQL (SQLite em memória):

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest tests -q
```

## Perfis e permissões

| Ação | Produtor | Artista | Músico |
|---|---|---|---|
| Aprovar/recusar cadastros, definir perfil | ✅ | — | — |
| Gerenciar integrantes | ✅ | — | — |
| Criar/editar/excluir eventos | ✅ | ✅ | — |
| Ver presenças de todos | ✅ | ✅ | — |
| Ver agenda e confirmar a própria presença | ✅* | ✅ | ✅ |

\* O produtor não tem integrante vinculado, então não confirma presença própria.
