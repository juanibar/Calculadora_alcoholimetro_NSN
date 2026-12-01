"""Corrección de un alcoholímetro volumétrico de vidrio común.

Densidad de mezclas de agua y etanol según OIML R 22 (1975), pp. 12–13.
Corrección del vidrio según el anexo I, tabla VIIIb, p. 6.
https://www.oiml.org/en/files/pdf_r/r022-e75.pdf
"""

from collections.abc import Callable
from functools import lru_cache


# Intervalo de trabajo de la aplicación, para muestras líquidas.
TEMP_MIN = 0.0
TEMP_MAX = 40.0
DILATACION_VIDRIO = 25e-6  # Coeficiente cúbico del vidrio común, por °C.

# Coeficientes en el orden de la publicación. Temperatura en °C,
# densidad en kg/m³ y fracción másica de etanol entre 0 y 1.
_A = (
    9.982012300e2, -1.929769495e2, 3.891238958e2, -1.668103923e3,
    1.352215441e4, -8.829278388e4, 3.062874042e5, -6.138381234e5,
    7.470172998e5, -5.478461354e5, 2.234460334e5, -3.903285426e4,
)
_B = (
    -2.0618513e-1, -5.2682542e-3, 3.6130013e-5,
    -3.8957702e-7, 7.1693540e-9, -9.9739231e-11,
)
_C = (
    (
        1.693443461530087e-1, -1.046914743455169e1, 7.196353469546523e1,
        -7.047478054272792e2, 3.924090430035045e3, -1.210164659068747e4,
        2.248646550400788e4, -2.605562982188164e4, 1.852373922069467e4,
        -7.420201433430137e3, 1.285617841998974e3,
    ),
    (
        -1.193013005057010e-2, 2.517399633803461e-1, -2.170575700536993,
        1.353034988843029e1, -5.029988758547014e1, 1.096355666577570e2,
        -1.422753946421155e2, 1.080435942856230e2, -4.414153236817392e1,
        7.442971530188783,
    ),
    (
        -6.802995733503803e-4, 1.876837790289664e-2, -2.002561813734156e-1,
        1.022992966719220, -2.895696483903638, 4.810060584300675,
        -4.672147440794683, 2.458043105903461, -5.411227621436812e-1,
    ),
    (
        4.075376675622027e-6, -8.763058573471110e-6,
        6.515031360099368e-6, -1.515784836987210e-6,
    ),
    (-2.788074354782409e-8, 1.345612883493354e-8),
)


def _polinomio(coeficientes: tuple[float, ...], x: float) -> float:
    """Evalúa por Horner un polinomio con coeficientes en orden ascendente."""
    valor = 0.0
    for coeficiente in reversed(coeficientes):
        valor = valor * x + coeficiente
    return valor


@lru_cache(maxsize=128)
def _coeficientes_densidad(temperatura: float) -> tuple[float, ...]:
    """Agrupa la fórmula de la OIML por potencias de la fracción másica."""
    delta = temperatura - 20.0
    coeficientes = list(_A)
    coeficientes[0] += delta * _polinomio(_B, delta)
    for grado, fila in enumerate(_C, start=1):
        factor = delta ** grado
        for indice, coeficiente in enumerate(fila, start=1):
            coeficientes[indice] += coeficiente * factor
    return tuple(coeficientes)


def _buscar_fraccion(objetivo: float, funcion_creciente: Callable[[float], float]) -> float:
    """Invierte en [0, 1] una función creciente con objetivo ya acotado."""
    inferior, superior = 0.0, 1.0
    for _ in range(42):
        medio = (inferior + superior) / 2.0
        if funcion_creciente(medio) < objetivo:
            inferior = medio
        else:
            superior = medio
    return (inferior + superior) / 2.0


def _porcentaje_volumen(fraccion: float, coeficientes: tuple[float, ...]) -> float:
    # Tanto el volumen del etanol puro como el de la mezcla se refieren
    # a la misma temperatura, la indicada por estos coeficientes.
    densidad_mezcla = _polinomio(coeficientes, fraccion)
    densidad_etanol = _polinomio(coeficientes, 1.0)
    return 100.0 * fraccion * densidad_mezcla / densidad_etanol


@lru_cache(maxsize=512)
def _densidad_de_la_marca(lectura: float, calibracion: float) -> float:
    coeficientes = _coeficientes_densidad(calibracion)
    fraccion = _buscar_fraccion(
        lectura, lambda masa: _porcentaje_volumen(masa, coeficientes)
    )
    return _polinomio(coeficientes, fraccion)


def corregir_lectura(
    lectura: float, temperatura_muestra: float, temperatura_calibracion: float
) -> float | None:
    """Devuelve % vol a la temperatura de calibración.

    Supone una escala en % vol referida a la temperatura marcada en el
    instrumento. Devuelve None si la densidad inferida es físicamente
    incompatible con agua y etanol. Las entradas fuera de rango dan ValueError.
    """
    if not 0.0 <= lectura <= 100.0:
        raise ValueError("La lectura debe estar entre 0 y 100 % vol.")
    for temperatura in (temperatura_muestra, temperatura_calibracion):
        if not TEMP_MIN <= temperatura <= TEMP_MAX:
            raise ValueError(f"La temperatura debe estar entre {TEMP_MIN:g} y {TEMP_MAX:g} °C.")
    if temperatura_muestra == temperatura_calibracion:
        return lectura

    densidad_marca = _densidad_de_la_marca(lectura, temperatura_calibracion)
    diferencia = temperatura_muestra - temperatura_calibracion
    densidad_muestra = densidad_marca * (1.0 - DILATACION_VIDRIO * diferencia)

    coef_muestra = _coeficientes_densidad(temperatura_muestra)
    densidad_agua = coef_muestra[0]
    densidad_etanol = _polinomio(coef_muestra, 1.0)
    if not densidad_etanol <= densidad_muestra <= densidad_agua:
        return None

    # La densidad disminuye con la fracción másica. Invertimos su opuesto,
    # que sí es creciente, para obtener la composición real de la muestra.
    fraccion = _buscar_fraccion(
        -densidad_muestra, lambda masa: -_polinomio(coef_muestra, masa)
    )
    return _porcentaje_volumen(fraccion, _coeficientes_densidad(temperatura_calibracion))
