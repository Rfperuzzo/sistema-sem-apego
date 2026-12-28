from tests.conftest import auth, login, register_and_approve

SHOW = {
    "title": "Show de sábado",
    "event_type": "show",
    "event_date": "2099-01-10",
    "start_time": "21:00:00",
    "soundcheck_time": "18:00:00",
    "location": "Bar do Zé",
}
REHEARSAL = {
    "title": "Ensaio",
    "event_type": "rehearsal",
    "event_date": "2099-01-08",
    "start_time": "19:00:00",
    "location": "Estúdio",
}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_cadastro_nasce_pendente_e_nao_loga(client):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "novo1",
            "password": "senha-do-integrante",
            "full_name": "Novo Integrante",
            "phone": "11999990000",
        },
    )
    assert response.status_code == 201
    response = client.post(
        "/api/auth/login", json={"username": "novo1", "password": "senha-do-integrante"}
    )
    assert response.status_code == 403


def test_cadastro_duplicado_retorna_409(client):
    payload = {
        "username": "dup1",
        "password": "senha-do-integrante",
        "full_name": "Duplicado",
        "phone": "11999990000",
    }
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409


def test_aprovacao_libera_login_com_perfil(client, producer_token):
    token = register_and_approve(client, producer_token, role="musician")
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["role"] == "musician"
    assert me.json()["member_id"] is not None


def test_musico_nao_cria_evento_mas_artista_cria(client, producer_token):
    musician = register_and_approve(client, producer_token, username="musico1", role="musician")
    assert client.post("/api/events", json=SHOW, headers=auth(musician)).status_code == 403

    artist = register_and_approve(client, producer_token, username="artista1", role="artist")
    response = client.post("/api/events", json=SHOW, headers=auth(artist))
    assert response.status_code == 201, response.text
    assert response.json()["soundcheck_time"] == "18:00:00"


def test_show_exige_passagem_de_som_e_ensaio_recusa(client, producer_token):
    sem_passagem = {k: v for k, v in SHOW.items() if k != "soundcheck_time"}
    assert client.post("/api/events", json=sem_passagem, headers=auth(producer_token)).status_code == 422
    ensaio_com_passagem = {**REHEARSAL, "soundcheck_time": "18:00:00"}
    assert client.post("/api/events", json=ensaio_com_passagem, headers=auth(producer_token)).status_code == 422
    assert client.post("/api/events", json=REHEARSAL, headers=auth(producer_token)).status_code == 201


def test_presenca_unica_e_atualizavel(client, producer_token):
    musician = register_and_approve(client, producer_token, username="musico1", role="musician")
    event = client.post("/api/events", json=SHOW, headers=auth(producer_token)).json()

    response = client.put(
        f"/api/events/{event['id']}/attendance/me", json={"status": "going"}, headers=auth(musician)
    )
    assert response.status_code == 200
    response = client.put(
        f"/api/events/{event['id']}/attendance/me", json={"status": "unavailable"}, headers=auth(musician)
    )
    assert response.status_code == 200
    mine = client.get(f"/api/events/{event['id']}/attendance/me", headers=auth(musician)).json()
    assert mine["status"] == "unavailable"

    # Produtor vê a lista completa com um único registro para o integrante.
    rows = client.get(f"/api/events/{event['id']}/attendance", headers=auth(producer_token)).json()
    assert len(rows) == 1
    assert rows[0]["status"] == "unavailable"


def test_sem_token_retorna_401(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_login_senha_errada_retorna_401(client):
    response = client.post("/api/auth/login", json={"username": "produtor", "password": "errada"})
    assert response.status_code == 401


def test_dashboard_conta_presencas(client, producer_token):
    musician = register_and_approve(client, producer_token, username="musico1", role="musician")
    event = client.post("/api/events", json=SHOW, headers=auth(producer_token)).json()
    client.put(f"/api/events/{event['id']}/attendance/me", json={"status": "going"}, headers=auth(musician))
    dashboard = client.get("/api/dashboard", headers=auth(musician)).json()
    assert dashboard["member_count"] == 1
    assert dashboard["confirmations"] == {"going": 1, "unavailable": 0, "pending": 0}
    assert dashboard["my_status"] == "going"
