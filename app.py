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
    if grupo.empty:
        st.info("Amplía el rango de edad o selecciona otro departamento para ver los gráficos.")
    else:
        st.subheader("Empleados por departamento")
        st.bar_chart(tabla.Departamento.value_counts().rename("Empleados"))
        st.subheader("Proporción que salió o permaneció")
        fig, ax = plt.subplots(figsize=(5, 3))
        conteo = tabla["Situación"].value_counts()
        ax.pie(conteo, labels=conteo.index, autopct="%1.1f%%",
               colors=[{"Salieron": "#cf6540", "Permanecieron": "#32748a"}[s] for s in conteo.index])
        st.pyplot(fig)
        plt.close(fig)
        st.subheader("Ingreso mensual según los años de experiencia")
        st.scatter_chart(tabla, x="Años de experiencia", y="Ingreso mensual", color="Situación")

salieron = df.loc[df.Attrition == "Yes", "MonthlyIncome"]
siguen = df.loc[df.Attrition == "No", "MonthlyIncome"]
with validar:
    st.subheader("¿Difiere el ingreso medio entre quienes salieron y quienes permanecieron?")
    st.caption("Comparación global de los empleados del archivo, independiente de los filtros.")
    if min(len(salieron), len(siguen)) >= 2 and salieron.var() + siguen.var() > 0:
        t, p = prueba_t_global(salieron, siguen)
        st.write(f"Ingreso medio de quienes salieron: {salieron.mean():,.2f}. "
                 f"Ingreso medio de quienes permanecieron: {siguen.mean():,.2f}.")
        st.write("Los datos aportan evidencia de una diferencia entre los ingresos medios."
                 if p < 0.05 else "Con estos datos no se distingue una diferencia clara entre los ingresos medios.")
        st.caption(f"Prueba t de dos muestras · t = {t:.4f} · p = {p:.3g}")
    else:
        st.info("Se necesitan dos grupos con al menos dos empleados cada uno y variación en los ingresos.")

with hallazgos:
    st.header("Hallazgos del conjunto completo")
        st.write("En los datos analizados, las personas con cargos de mayor nivel tendian a ganar mas al mes. Para revisar esta diferencia, Recursos Humanos puede comparar los ingresos de personas del mismo departamento y con experiencia similar. Asi podra ver si el patron tambien aparece entre empleados con trayectorias comparables.")
    st.subheader("¿Qué analicé?")
    st.write(f"En el archivo hay {len(df):,} registros completos de empleados. El análisis compara el ingreso mensual de quienes salieron y quienes permanecieron. También permite explorar cómo se distribuye el personal entre departamentos y cómo cambia el ingreso a lo largo de la trayectoria laboral.")
    st.subheader("¿Qué encontré?")
    st.write(f"En el conjunto completo salieron {len(salieron)} personas y permanecieron {len(siguen)}. El gráfico de proporciones permite ver cuánto representa cada grupo dentro de la selección actual. El gráfico de experiencia muestra un punto por empleado y permite observar cuánto difieren los ingresos de personas con años de trabajo similares.")
    if len(salieron) and len(siguen):
        st.write(f"En promedio, quienes salieron tenían un ingreso mensual de {salieron.mean():,.2f}, frente a {siguen.mean():,.2f} entre quienes permanecieron.")
    st.subheader("¿Qué significa?")
    st.write("Una diferencia salarial entre ambos grupos puede orientar preguntas sobre la retención de talento. Los registros describen la situación de los empleados y por sí solos no permiten determinar qué motivó una salida individual.")
    st.subheader("¿Qué se recomendaría?")
    st.write("Antes de cambiar la política salarial, conviene comparar personas con responsabilidades y experiencia similares. Recursos humanos podría complementar esa revisión con entrevistas de salida para saber qué peso tuvieron la remuneración, las oportunidades de ascenso y las condiciones de trabajo en la decisión de cada persona.")
