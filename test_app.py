import html
import re
import string
import pytest
from app import app, evaluar_fuerza


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def extraer_password(html_texto):
    coincidencia = re.search(r'<div class="result-box">(.*?)</div>', html_texto)
    assert coincidencia is not None, "No se encontró la contraseña en el HTML."
    return html.unescape(coincidencia.group(1))


@pytest.mark.parametrize(
    "longitud, tipos, esperado",
    [
        (16, 4, "Muy fuerte"),
        (12, 2, "Fuerte"),
        (8, 1, "Media"),
        (6, 1, "Débil"),
    ],
)
def test_evaluar_fuerza(longitud, tipos, esperado):
    assert evaluar_fuerza(longitud, tipos) == esperado


def test_get_pagina_inicio(client):
    respuesta = client.get("/")
    texto = respuesta.get_data(as_text=True)
    assert respuesta.status_code == 200
    assert "Generador de Contraseñas" in texto
    assert '<div class="result-box">' not in texto


def test_post_generar_password_completa(client):
    respuesta = client.post("/", data={
        "longitud": "20",
        "mayusculas": "on",
        "numeros": "on",
        "simbolos": "on",
    })
    texto = respuesta.get_data(as_text=True)
    password = extraer_password(texto)

    assert respuesta.status_code == 200
    assert len(password) == 20
    assert "Muy fuerte" in texto


def test_post_solo_minusculas(client):
    respuesta = client.post("/", data={"longitud": "15"})
    password = extraer_password(respuesta.get_data(as_text=True))

    assert len(password) == 15
    assert all(c in string.ascii_lowercase for c in password)


@pytest.mark.parametrize(
    "entrada, longitud_esperada",
    [
        ("2", 6),      # Menor al mínimo -> ajusta a 6
        ("100", 64),   # Mayor al máximo -> ajusta a 64
        ("abc", 16),   # Inválido -> usa 16 por defecto
    ],
)
def test_limites_y_valor_invalido_de_longitud(client, entrada, longitud_esperada):
    respuesta = client.post("/", data={"longitud": entrada})
    password = extraer_password(respuesta.get_data(as_text=True))
    assert len(password) == longitud_esperada