# Argentina frente a Australia, Canadá y Perú: ¿acumulación o productividad?

Código y datos para replicar el trabajo final de **Macroeconomía III** (Maestría en Economía, UCEMA, primavera 2026, prof. Guillermo Gallacher).
Autor: Alejandro Bedoya.

**Pregunta.** ¿Cuánto de la caída relativa del ingreso de Argentina (79% del de EE.UU. en 1950, 37% en 2023) se explica por acumulación de capital físico y humano, y cuánto por productividad?

**Método.** Dos ejercicios con los mismos datos:
1. Contabilidad del desarrollo de Jones (2016), con α = 1/3 (sensibilidad: 0,25 y 0,40).
2. Regresión de Solow aumentado de Mankiw, Romer y Weil (1992) con 90 países, 1960–2019.

**Resultado preliminar.** La brecha de nivel con EE.UU. en 2019 es casi toda productividad (85–91% según α), y el menor ahorro y la menor educación anticipan 63–78% de la diferencia de crecimiento con Australia y Canadá. El desvío que el modelo no anticipa en Argentina no es estadísticamente distinguible de cero. Los resultados son descriptivos, no causales.

- Paper (PDF): [`paper/paper.pdf`](paper/paper.pdf)
- Post de Substack: *[pegar el link acá]*

## Estructura

```
datos/
  pwt110.xlsx                    Penn World Table 11.0 (archivo original, hoja "Data")
  pwt11_variables_usadas.csv     Extracto con las variables usadas
codigo/
  analisis.py                    Todo el análisis: contabilidad, regresión, tablas y figuras
resultados/
  figuras/                       Figuras 1 a 3 (PDF y PNG)
  tablas/                        Tablas del paper (.tex) y salidas en .csv
  numeros.json                   Números citados en el texto
paper/
  paper.tex, paper.pdf, paper.bbl
requirements.txt
```

## Cómo replicar

Requiere Python 3.9 o superior.

```bash
git clone <URL-del-repositorio>
cd <carpeta-del-repositorio>
pip install -r requirements.txt
python codigo/analisis.py
```

El script se corre desde la carpeta raíz, tarda unos 5 segundos y regenera `resultados/figuras/`, `resultados/tablas/` y `resultados/numeros.json`. Los resultados se reprodujeron idénticos al rehacerlos desde cero.

Para recompilar el paper: `cd paper && pdflatex paper.tex && pdflatex paper.tex` (usa las tablas y figuras de `resultados/`).

## Datos

- **Fuente única:** Penn World Table 11.0, Groningen Growth and Development Centre, Universidad de Groningen. <https://www.ggdc.net/pwt>
- **Descarga:** archivo Excel `pwt110.xlsx` (hoja `Data`), noviembre de 2026. Cobertura: 185 países, 1950–2023. Las definiciones están en la hoja `Legend`.
- **Cita:** Feenstra, R. C., Inklaar, R. y Timmer, M. P. (2015). The Next Generation of the Penn World Table. *American Economic Review*, 105(10), 3150–3182.

| Variable PWT | Qué es | Uso |
|---|---|---|
| `rgdpna` | PBI real a precios nacionales constantes | producto por trabajador y per cápita |
| `pop` | Población | per cápita; crecimiento de la población |
| `emp` | Personas ocupadas | producto por trabajador |
| `rnna` | Stock de capital | capital/producto (Jones) |
| `hc` | Índice de capital humano | Jones y regresión |
| `csh_i` | Participación de la inversión en el PBI | ahorro (regresión) |
| `labsh` | Participación del trabajo | solo sensibilidad de α |

La muestra de la regresión (90 países con datos completos entre 1960 y 2019) está en `resultados/tablas/muestra_90_paises.csv`.

## Uso de IA

Se usó IA (Claude, de Anthropic) para ubicar la fuente de datos, escribir y depurar el código en Python y revisar la redacción. La pregunta, el diseño del análisis, la interpretación y las conclusiones son del autor.

## Licencia

Código: MIT (ver `LICENSE`). Los datos de la PWT 11.0 se distribuyen bajo los términos del GGDC (CC BY 4.0); citar a Feenstra et al. (2015).
