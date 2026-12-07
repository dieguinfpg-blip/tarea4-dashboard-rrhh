from io import BytesIO
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

import matplotlib.pyplot as plt
from scipy.stats import ttest_ind
import pandas as pd
import streamlit as st


CSV = "WA_Fn-UseC_-HR-Employee-Attrition.csv"
URL = "https://www.kaggle.com/api/v1/datasets/download/pavansubhasht/ibm-hr-analytics-attrition-dataset"


@st.cache_data
def cargar_datos():
    archivo = Path(__file__).with_name(CSV)
    if archivo.exists():
        return pd.read_csv(archivo)
    with urlopen(URL, timeout=15) as respuesta:
        contenido = respuesta.read()
    with ZipFile(BytesIO(contenido)) as datos:
        with datos.open(CSV) as tabla:
            return pd.read_csv(tabla)


@st.cache_data
def prueba_t_global(salieron, siguen):
    resultado = ttest_ind(salieron, siguen, equal_var=True)
    return float(resultado.statistic), float(resultado.pvalue)


st.set_page_config(page_title="Rotación de personal", layout="wide")
st.title("Rotación de personal e ingresos")
st.caption("IBM HR Analytics · Exploración de empleados por departamento y edad")

try:
    df = cargar_datos()
except (URLError, TimeoutError, OSError, BadZipFile, KeyError):
    st.info("Sube el CSV de IBM HR Analytics para abrir el dashboard.")
    archivo = st.file_uploader("Archivo de empleados", type="csv")
    if archivo is None:
        st.stop()
    try:
        df = pd.read_csv(archivo)
        if df.empty:
            raise pd.errors.EmptyDataError("Sin registros")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError):
        st.error("No se pudo leer el archivo. Comprueba que sea un CSV con datos y vuelve a subirlo.")
        st.stop()

columnas = ["Department", "Age", "MonthlyIncome", "Attrition", "TotalWorkingYears"]
if not set(columnas).issubset(df.columns):
    st.error("El CSV debe incluir estas columnas: " + ", ".join(columnas))
    st.stop()

df = df[columnas].copy()
for campo in ["Age", "MonthlyIncome", "TotalWorkingYears"]:
    df[campo] = pd.to_numeric(df[campo], errors="coerce")
df = df.dropna()
df = df[df["Attrition"].isin(["Yes", "No"])]
if df.empty:
    st.error("No hay registros completos que se puedan analizar.")
    st.stop()

st.sidebar.header("Filtros")
area = st.sidebar.selectbox("Departamento", ["Todos", *sorted(df.Department.unique())])
minima, maxima = int(df.Age.min()), int(df.Age.max())
edades = (minima, maxima)
if minima < maxima:
    edades = st.sidebar.slider("Edad en años", minima, maxima, edades)
grupo = df[df.Age.between(*edades)]
if area != "Todos":
    grupo = grupo[grupo.Department == area]

explorar, graficos, validar, hallazgos = st.tabs(
    ["Exploración", "Visualizaciones", "Validación estadística", "Hallazgos"]
)
tabla = grupo.rename(columns={"Department": "Departamento", "Age": "Edad",
    "MonthlyIncome": "Ingreso mensual", "TotalWorkingYears": "Años de experiencia",
    "Attrition": "Situación"}).copy()
tabla["Situación"] = tabla["Situación"].map({"Yes": "Salieron", "No": "Permanecieron"})
ingreso = grupo.MonthlyIncome

with explorar:
    a, b, c = st.columns(3)
    a.metric("Empleados", len(grupo))
    b.metric("Ingreso mensual medio", f"{ingreso.mean():,.2f}" if len(grupo) else "—")
    c.metric("Desviación estándar del ingreso", f"{ingreso.std():,.2f}" if len(grupo) > 1 else "—")
    st.caption("La desviación indica cuánto varían los ingresos y requiere al menos dos registros.")
    st.dataframe(tabla, hide_index=True)

with graficos:
    st.caption(f"Empleados seleccionados: {len(grupo)}")
