# Frontend web

Site responsivo do Grupo Sem Apego (dashboard baseado no Stitch), ligado à API
do backend: login, cadastro, dashboard com próximo evento e confirmação de
presença, gestão de integrantes e de eventos conforme o perfil.

- Páginas: `login.html`, `register.html`, `index.html` (dashboard), `members.html`
- `api.js`: cliente da API (`window.API_BASE_URL`, padrão `http://127.0.0.1:8000/api`);
  o token fica apenas na sessão atual do navegador (`sessionStorage`).
- Tailwind CSS e fontes são carregados de CDN (precisa de internet);
  imagens locais em `images/`.

Para rodar: sirva a pasta em http://127.0.0.1:5500 (ver `docs/como-rodar.md`
na raiz) com a API no ar em http://127.0.0.1:8000.
