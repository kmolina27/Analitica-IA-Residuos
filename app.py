import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="EDA - Residuos domiciliarios", page_icon="♻️", layout="wide")
st.title("♻️ Exploración de residuos domiciliarios")
st.caption("Aplicación de análisis exploratorio de datos (EDA) con datos sintéticos.")

COLUMNAS_REQUERIDAS = [
    "id_hogar",
    "fecha_registro",
    "barrio",
    "estrato",
    "personas_hogar",
    "tipo_vivienda",
    "residuos_organicos_kg",
    "residuos_reciclables_kg",
    "residuos_no_aprovechables_kg",
    "separa_residuos",
]

@st.cache_data
def leer_csv(archivo):
    """Lee un CSV y convierte la fecha al tipo datetime."""
    datos = pd.read_csv(archivo)
    faltantes = [col for col in COLUMNAS_REQUERIDAS if col not in datos.columns]

    if faltantes:
        raise ValueError(
            "El CSV no tiene la estructura requerida. "
            f"Faltan estas columnas: {', '.join(faltantes)}"
        )

    datos = datos[COLUMNAS_REQUERIDAS].copy()
    datos["fecha_registro"] = pd.to_datetime(
        datos["fecha_registro"], errors="coerce"
    )

    if datos["fecha_registro"].isna().any():
        raise ValueError(
            "La columna 'fecha_registro' contiene fechas vacías o inválidas. "
            "Usa fechas con formato AAAA-MM-DD."
        )

    columnas_numericas = [
        "id_hogar", "estrato", "personas_hogar",
        "residuos_organicos_kg", "residuos_reciclables_kg",
        "residuos_no_aprovechables_kg",
    ]
    for columna in columnas_numericas:
        datos[columna] = pd.to_numeric(datos[columna], errors="coerce")

    if datos[columnas_numericas].isna().any().any():
        raise ValueError(
            "Hay valores vacíos o no numéricos en las columnas numéricas."
        )

    return datos

st.sidebar.header("Carga de información")
archivo_cargado = st.sidebar.file_uploader(
    "Cargar archivo CSV",
    type=["csv"],
    help="El archivo debe contener las mismas 10 columnas de la base de residuos."
)

if archivo_cargado is not None:
    try:
        df = leer_csv(archivo_cargado)
        st.sidebar.success(
            f"Archivo cargado correctamente: {len(df):,} registros"
        )
    except Exception as error:
        st.error(f"No fue posible cargar el archivo: {error}")
        st.stop()
else:
    ruta_csv = Path(__file__).resolve().parent / "residuos_domiciliarios.csv"
    if not ruta_csv.exists():
        st.warning(
            "Carga un archivo CSV desde el panel lateral. "
            "También puedes agregar 'residuos_domiciliarios.csv' "
            "a la misma carpeta de app.py en GitHub."
        )
        st.stop()

    try:
        df = leer_csv(ruta_csv)
        st.sidebar.info("Usando la base de datos predeterminada.")
    except Exception as error:
        st.error(f"No fue posible leer la base predeterminada: {error}")
        st.stop()

st.sidebar.caption(
    "Estructura requerida: 10 columnas. "
    "Puedes consultar el diccionario de datos en el README del proyecto."
