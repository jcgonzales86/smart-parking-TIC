
import pytest

from monitor import obtener_nivel


@pytest.mark.parametrize(
    "ocupados, nivel_esperado",
    [
        (0, "NORMAL"),
        (6, "NORMAL"),
        (7, "ELEVADO"),
        (9, "ELEVADO"),
        (10, "CRITICO"),
        (11, "CRITICO"),
        (12, "LLENO"),
    ],
    ids=[
        "UT01_normal_minimo",
        "UT02_normal_maximo",
        "UT03_elevado_minimo",
        "UT04_elevado_maximo",
        "UT05_critico_minimo",
        "UT06_critico_maximo",
        "UT07_lleno",
    ],
)
def test_obtener_nivel(ocupados, nivel_esperado):
    assert obtener_nivel(ocupados) == nivel_esperado
