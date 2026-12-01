"""Aplicación Streamlit de NoSoyNormal Cervecería."""

import streamlit as st

from alcoholometria import TEMP_MAX, TEMP_MIN, corregir_lectura


st.set_page_config(
    page_title="Corrección de alcoholímetro · NoSoyNormal Cervecería",
    page_icon="🧪",
    layout="centered",
)

SITIO_NSN = "https://www.nosoynormalcerveceria.com"
FUENTE_OIML = "https://www.oiml.org/en/files/pdf_r/r022-e75.pdf"


def temperatura_texto(valor: float) -> str:
    return f"{valor:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def graduacion_texto(valor: float) -> str:
    return f"{valor:.1f}".replace(".", ",")


def limpiar_resultado() -> None:
    st.session_state.pop("graduacion_corregida", None)


def mostrar_tabla(calibracion: float, desde_temp: int, desde_lectura: int) -> None:
    temperaturas = range(desde_temp, desde_temp + 11)
    lecturas = range(desde_lectura, desde_lectura + 11)
    encabezados = "".join(f'<th scope="col">{lectura}</th>' for lectura in lecturas)
    filas = []
    hay_celdas_vacias = False
    for temperatura in temperaturas:
        celdas = []
        for lectura in lecturas:
            corregida = corregir_lectura(lectura, temperatura, calibracion)
            if corregida is None:
                hay_celdas_vacias = True
                celdas.append('<td aria-label="Fuera de escala">—</td>')
            else:
                celdas.append(f"<td>{graduacion_texto(corregida)}</td>")
        filas.append(
            f'<tr><th scope="row">{temperatura}</th>{"".join(celdas)}</tr>'
        )

    st.html(f"""
        <div class="nsn-scroll" role="region" tabindex="0"
             aria-label="Tabla de corrección manual. Desplazamiento horizontal disponible.">
          <table class="nsn-tabla" aria-label="Graduación corregida a {temperatura_texto(calibracion)} °C, en porcentaje de alcohol por volumen">
            <thead>
              <tr>
                <th scope="col" rowspan="2">Muestra<br>(°C)</th>
                <th scope="colgroup" colspan="{len(lecturas)}">Lectura del alcoholímetro (% vol)</th>
              </tr>
              <tr>{encabezados}</tr>
            </thead>
            <tbody>{"".join(filas)}</tbody>
          </table>
        </div>
    """)
    if hay_celdas_vacias:
        st.caption("El guion (—) indica que esa combinación queda fuera de la escala de 0 a 100 % vol.")


st.html(f"""
    <style>
      [data-testid="stMainBlockContainer"] {{ padding-top: 4.75rem; }}
      [data-testid="stMain"] h1 {{ text-wrap: balance; }}
      @media (max-width: 640px) {{
        [data-testid="stMainBlockContainer"] {{ padding-top: 4rem; }}
        [data-testid="stMain"] h1 {{ font-size: 2.125rem; line-height: 1.18; }}
      }}
      .nsn-enlace {{
        display: block; padding: .7rem 1rem; border-radius: .35rem;
        background: #f6f6f6; color: #0868a0 !important; font-size: .97rem;
        line-height: 1.45; font-weight: 650; text-decoration: none !important;
        overflow-wrap: anywhere;
      }}
      .nsn-enlace:hover, .nsn-enlace:focus-visible {{ text-decoration: underline !important; }}
      .nsn-scroll {{
        max-width: 100%; overflow-x: auto; border: 1px solid #d6d8db;
        border-radius: .5rem; background: #fff; color: #292a2d;
      }}
      .nsn-scroll:focus-visible {{ outline: 2px solid #0868a0; outline-offset: 2px; }}
      table.nsn-tabla {{
        width: 100%; min-width: 38rem; border-spacing: 0; border-collapse: separate;
        font-size: .9rem; line-height: 1.4; font-variant-numeric: tabular-nums;
      }}
      .nsn-tabla th, .nsn-tabla td {{
        padding: .48rem .28rem; text-align: center; white-space: nowrap;
        border: 0; border-bottom: 1px solid #e5e6e8;
      }}
      .nsn-tabla thead th, .nsn-tabla tbody th {{ background: #f4f5f6; font-weight: 650; }}
      .nsn-tabla th[rowspan], .nsn-tabla th[scope="row"] {{
        position: sticky; left: 0; z-index: 1; border-right: 1px solid #d6d8db;
      }}
      .nsn-tabla tbody tr:nth-child(even) td {{ background: #fafafb; }}
      .nsn-tabla tbody tr:hover > * {{ background: #eef5f9; }}
      .nsn-tabla tbody tr:last-child > * {{ border-bottom: 0; }}
    </style>
    <a class="nsn-enlace" href="{SITIO_NSN}" target="_blank" rel="noopener noreferrer">Mirá más calculadoras para productores de bebidas en www.nosoynormalcerveceria.com</a>
""")

st.title("🧪 Corrección de alcoholímetro por temperatura")
st.markdown(
    "Ingresá los datos y presioná **Calcular** para saber qué marcaría tu "
    "alcoholímetro a su temperatura de calibración. Usalo con mezclas de "
    "agua y alcohol, como un destilado antes de agregarle almíbar."
)

calibracion = st.number_input(
    "¿A qué temperatura está calibrado tu alcoholímetro? (°C)",
    min_value=TEMP_MIN, max_value=TEMP_MAX, value=20.0, step=0.1, format="%.2f",
    key="calibracion", on_change=limpiar_resultado,
    help="Buscá la temperatura de referencia impresa en el instrumento. Por ejemplo, 15 °C o 20 °C.",
)
muestra = st.number_input(
    "¿A qué temperatura está la muestra? (°C)",
    min_value=TEMP_MIN, max_value=TEMP_MAX, value=25.0, step=0.1, format="%.1f",
    key="muestra", on_change=limpiar_resultado,
    help=f"Podés ingresar temperaturas entre {TEMP_MIN:g} y {TEMP_MAX:g} °C.",
)
st.caption("Usá la temperatura ambiente solo si el líquido ya está a esa misma temperatura.")
lectura = st.number_input(
    "¿Qué lectura obtuviste en el alcoholímetro? (% vol)",
    min_value=0.0, max_value=100.0, value=40.0, step=0.1, format="%.1f",
    key="lectura", on_change=limpiar_resultado,
)

if st.button("Calcular", disabled=None in (lectura, muestra, calibracion)):
    st.session_state["graduacion_corregida"] = corregir_lectura(lectura, muestra, calibracion)

if "graduacion_corregida" in st.session_state:
    resultado = st.session_state["graduacion_corregida"]
    if resultado is None:
        st.warning(
            "Esta combinación queda fuera de la escala de 0 a 100 % vol para una mezcla "
            "de agua y alcohol. Revisá la lectura y ambas temperaturas."
        )
    else:
        with st.container(border=True):
            st.metric(
                f"Graduación corregida a {temperatura_texto(calibracion)} °C",
                f"{graduacion_texto(resultado)} % vol",
            )
            if muestra == calibracion:
                st.caption("La muestra está a la temperatura de calibración.")
            else:
                st.caption(
                    f"Lectura original de {graduacion_texto(lectura)} % vol "
                    f"a {temperatura_texto(muestra)} °C."
                )

st.divider()
st.subheader("Tabla de corrección manual")
if calibracion is None:
    st.info("Ingresá la temperatura de calibración de tu alcoholímetro para consultar la tabla.")
else:
    st.markdown(
        "Buscá la **temperatura de la muestra** en las filas y la **lectura del "
        "alcoholímetro** en las columnas. El cruce indica la graduación corregida "
        f"en **% vol a {temperatura_texto(calibracion)} °C**."
    )
    col_temp, col_lectura = st.columns(2)
    desde_temp = col_temp.selectbox(
        "Tramo de temperatura de la muestra",
        range(int(TEMP_MIN), int(TEMP_MAX), 10), index=2, key="tramo_temperatura",
        format_func=lambda inicio: f"{inicio} a {inicio + 10} °C",
    )
    desde_lectura = col_lectura.selectbox(
        "Tramo de lectura del alcoholímetro",
        range(0, 100, 10), index=4, key="tramo_lectura",
        format_func=lambda inicio: f"{inicio} a {inicio + 10} % vol",
    )
    mostrar_tabla(calibracion, desde_temp, desde_lectura)

with st.expander("¿Cómo se calcula la corrección?"):
    st.markdown(
        "La calculadora obtiene la densidad de la mezcla de agua y etanol y tiene en "
        "cuenta la dilatación del vidrio común del alcoholímetro. La tabla usa el "
        "mismo cálculo y muestra el resultado redondeado a una décima de % vol."
    )
    st.markdown(
        "El modelo toma como referencia la temperatura que figura en la escala. "
        "La referencia internacional es 20 °C. Para otras calibraciones se aplica "
        "la misma relación física a la temperatura elegida. El azúcar y otros "
        "sólidos disueltos cambian la densidad y alteran la lectura directa."
    )
    st.markdown(f"[Tablas alcoholométricas internacionales · OIML R 22 (PDF)]({FUENTE_OIML})")
