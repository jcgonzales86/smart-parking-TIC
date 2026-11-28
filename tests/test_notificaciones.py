
from unittest.mock import Mock

import pytest

import monitor


@pytest.mark.parametrize(
    "nivel_anterior, nivel_nuevo, enviar_alerta",
    [
        ("NORMAL", "ELEVADO", False),
        ("ELEVADO", "CRITICO", True),
        ("CRITICO", "CRITICO", False),
        ("CRITICO", "LLENO", True),
        ("LLENO", "LLENO", False),
        ("LLENO", "CRITICO", True),
        ("CRITICO", "ELEVADO", False),
    ],
    ids=[
        "UT14_normal_a_elevado",
        "UT15_elevado_a_critico",
        "UT16_critico_sin_cambio",
        "UT17_critico_a_lleno",
        "UT18_lleno_sin_cambio",
        "UT19_lleno_a_critico",
        "UT20_critico_a_elevado",
    ],
)
def test_evaluar_alerta(
    monkeypatch,
    nivel_anterior,
    nivel_nuevo,
    enviar_alerta,
):
    monkeypatch.setattr(
        monitor,
        "ultimo_nivel",
        nivel_anterior,
    )

    executor = Mock()

    resumen = {"nivel": nivel_nuevo}

    monitor.evaluar_alerta(resumen, executor)

    if enviar_alerta:
        executor.submit.assert_called_once_with(
            monitor.enviar_alerta,
            resumen,
        )
    else:
        executor.submit.assert_not_called()

    assert monitor.ultimo_nivel == nivel_nuevo
