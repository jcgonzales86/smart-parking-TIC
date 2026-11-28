
import pytest

import monitor


@pytest.fixture
def configurar_espacios(monkeypatch):

    def configurar(ocupados_a=0, ocupados_b=0):
        espacios = {
            f"{zona}{numero:02d}": int(numero <= ocupados)
            for zona, ocupados in [
                ("A", ocupados_a),
                ("B", ocupados_b),
            ]
            for numero in range(1, 7)
        }

        monkeypatch.setattr(monitor, "ESPACIOS", espacios)

    return configurar


def test_UT08_capacidad_total(configurar_espacios):
    configurar_espacios()

    resumen = monitor.calcular_resumen()

    assert resumen["capacidad_total"] == 12


def test_UT09_espacios_disponibles(configurar_espacios):
    configurar_espacios(4, 4)

    resumen = monitor.calcular_resumen()

    assert resumen["ocupados"] == 8
    assert resumen["disponibles"] == 4


def test_UT10_porcentaje_ocupacion(configurar_espacios):
    configurar_espacios(4, 5)

    resumen = monitor.calcular_resumen()

    assert resumen["porcentaje_ocupacion"] == 75.0


def test_UT11_disponibilidad_zona_a(configurar_espacios):
    configurar_espacios(4, 0)

    resumen = monitor.calcular_resumen()

    assert resumen["zona_a_disponibles"] == 2


def test_UT12_disponibilidad_zona_b(configurar_espacios):
    configurar_espacios(0, 5)

    resumen = monitor.calcular_resumen()

    assert resumen["zona_b_disponibles"] == 1


def test_UT13_sensores_sin_inicializar(monkeypatch):
    espacios = {
        f"{zona}{numero:02d}": None
        for zona in ("A", "B")
        for numero in range(1, 7)
    }

    monkeypatch.setattr(monitor, "ESPACIOS", espacios)

    resumen = monitor.calcular_resumen()

    assert resumen["nivel"] == "INICIALIZANDO"
    assert resumen["desconocidos"] == 12
    assert resumen["porcentaje_ocupacion"] is None
    assert resumen["disponibles"] == 0
    assert resumen["ocupados"] == 0
