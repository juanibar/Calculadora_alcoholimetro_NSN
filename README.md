# Corrección de alcoholímetro por temperatura

Calculadora de NoSoyNormal Cervecería para alcoholímetros de vidrio común con escala en % vol. Devuelve la graduación que marcaría el instrumento a su temperatura de calibración. Incluye una tabla manual que se actualiza al cambiar esa temperatura.

## Probar en VS Code

Abrí la carpeta que contiene `app.py` en VS Code. Usá Python 3.11 o posterior. La versión probada es 3.12. En la terminal de esa carpeta, con el entorno de Python que vayas a usar, ejecutá estos dos comandos.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Desplegar en Streamlit Community Cloud

Subí a la raíz de tu repositorio el contenido de esta carpeta, incluida `.streamlit/config.toml`, que define el tema visual. Al crear la aplicación en Streamlit Community Cloud, elegí tu repositorio y rama, seleccioná Python 3.12 e indicá `app.py` como archivo principal.

## Usar la calculadora y la tabla

Ingresá la temperatura impresa en el alcoholímetro, la temperatura del líquido y la lectura en % vol. Si el líquido está en equilibrio térmico con el ambiente, podés usar la temperatura ambiente. Presioná **Calcular**.

Para usar la tabla, elegí la calibración y bajá hasta **Tabla de corrección manual**. Seleccioná los tramos que contengan tu medición. Cruzá la fila de temperatura con la columna de lectura. Cada celda ya contiene el valor corregido a la temperatura de calibración. Los tramos avanzan de a diez y muestran todos los valores enteros, incluidos sus extremos. En el celular podés desplazar la tabla hacia los costados.

| Calibración | Temperatura de la muestra | Lectura | Graduación corregida |
| --- | --- | --- | --- |
| 20 °C | 25 °C | 40,0 % vol | 38,0 % vol a 20 °C |
| 20 °C | 20 °C | 40,0 % vol | 40,0 % vol a 20 °C |
| 15 °C | 25 °C | 57,0 % vol | 53,4 % vol a 15 °C |

## Alcance y método

La aplicación trabaja entre 0 y 40 °C y admite lecturas de 0 a 100 % vol. Está pensada para mezclas líquidas de agua y etanol y destilados sin endulzar. El azúcar, el extracto y otros solutos alteran la lectura del instrumento. Un guion en la tabla indica que la densidad deducida de esa combinación cae fuera de los límites del agua y el etanol.

El módulo `alcoholometria.py` calcula la densidad a partir de la fracción másica de etanol usando el polinomio de la OIML. Convierte la lectura en densidad a la temperatura de calibración y aplica la corrección por dilatación del vidrio común (25 × 10⁻⁶ por °C). Con la densidad a la temperatura de la muestra obtiene la fracción másica real y de ella el % vol referido a la calibración elegida. El redondeo a una décima se aplica al mostrar el resultado.

La OIML define la referencia internacional a 20 °C. Para un instrumento cuya escala está graduada en % vol a otra temperatura, la aplicación refiere a esa temperatura tanto el volumen del etanol puro como el de la mezcla. [OIML R 22, anexo I y págs. 12–13](https://www.oiml.org/en/files/pdf_r/r022-e75.pdf)

El ejemplo de 57 % vol a 25 °C con referencia a 15 °C también figura en la tabla de fuerza real del INV. [Instituto Nacional de Vitivinicultura, anexo III](https://www.argentina.gob.ar/normativa/nacional/resoluci%C3%B3n-57-1998-51182/texto)
