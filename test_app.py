from fastapi.testclient import TestClient
from gateway import app
import pytest

cliente_prueba = TestClient(app)

def test_cargar_interfaz_html_ok():
    """Verifica que el API Gateway sirva correctamente el HTML del Frontend"""
    respuesta = cliente_prueba.get("/")
    assert respuesta.status_code == 200
    assert "Sistema Académico" in respuesta.text

def test_ruteo_estudiantes_caido_o_activo():
    """Verifica que las rutas hacia estudiantes respondan adecuadamente (200 o el 503 controlado si el microservicio está apagado)"""
    respuesta = cliente_prueba.get("/estudiantes")
    assert respuesta.status_code in [200, 503]
