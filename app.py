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
)

st.sidebar.header("Filtros")
barrios = st.sidebar.multiselect("Barrio", sorted(df["barrio"].unique()), default=sorted(df["barrio"].unique()))
estratos = st.sidebar.multiselect("Estrato", sorted(df["estrato"].unique()), default=sorted(df["estrato"].unique()))
separacion = st.sidebar.multiselect("¿Separa residuos?", sorted(df["separa_residuos"].unique()), default=sorted(df["separa_residuos"].unique()))

filtrado = df[
    df["barrio"].isin(barrios) &
    df["estrato"].isin(estratos) &
    df["separa_residuos"].isin(separacion)
].copy()

if filtrado.empty:
    st.warning("No hay registros para los filtros seleccionados.")
    st.stop()

filtrado["total_residuos_kg"] = (
    filtrado["residuos_organicos_kg"] +
    filtrado["residuos_reciclables_kg"] +
    filtrado["residuos_no_aprovechables_kg"]
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Hogares", f"{len(filtrado):,}")
c2.metric("Generación total", f"{filtrado['total_residuos_kg'].sum():,.1f} kg")
c3.metric("Promedio por hogar", f"{filtrado['total_residuos_kg'].mean():,.2f} kg")
c4.metric("Hogares que separan", f"{(filtrado['separa_residuos'] == 'Sí').mean():.1%}")

st.subheader("1. Vista general de los datos")
with st.expander("Mostrar primeras filas"):
    st.dataframe(filtrado.head(20), use_container_width=True)
st.write("**Dimensiones:**", filtrado.shape)
st.write("**Tipos de datos y valores nulos**")
resumen = pd.DataFrame({
    "tipo_dato": filtrado.dtypes.astype(str),
    "valores_nulos": filtrado.isna().sum(),
    "valores_unicos": filtrado.nunique()
})
st.dataframe(resumen, use_container_width=True)

st.subheader("2. Distribución de la generación de residuos")
col1, col2 = st.columns(2)
with col1:
    fig = px.histogram(filtrado, x="total_residuos_kg", nbins=30,
                       title="Distribución del total generado por hogar",
                       labels={"total_residuos_kg": "Residuos (kg)"})
    st.plotly_chart(fig, use_container_width=True)
with col2:
    cantidades = filtrado[["residuos_organicos_kg", "residuos_reciclables_kg",
                           "residuos_no_aprovechables_kg"]].sum().rename_axis("tipo").reset_index(name="kg")
    fig = px.pie(cantidades, names="tipo", values="kg", title="Participación por tipo de residuo")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("3. Comparaciones por barrio y estrato")
col3, col4 = st.columns(2)
with col3:
    por_barrio = filtrado.groupby("barrio", as_index=False)["total_residuos_kg"].mean()
    fig = px.bar(por_barrio, x="barrio", y="total_residuos_kg",
                 title="Generación promedio por barrio",
                 labels={"barrio": "Barrio", "total_residuos_kg": "Promedio (kg)"})
    st.plotly_chart(fig, use_container_width=True)
with col4:
    por_estrato = filtrado.groupby("estrato", as_index=False)["total_residuos_kg"].mean()
    fig = px.bar(por_estrato, x="estrato", y="total_residuos_kg",
                 title="Generación promedio por estrato",
                 labels={"estrato": "Estrato", "total_residuos_kg": "Promedio (kg)"})
    st.plotly_chart(fig, use_container_width=True)

st.subheader("4. Evolución temporal")
temporal = filtrado.set_index("fecha_registro").resample("MS")[
    ["residuos_organicos_kg", "residuos_reciclables_kg", "residuos_no_aprovechables_kg"]
].sum().reset_index().melt(id_vars="fecha_registro", var_name="tipo_residuo", value_name="kg")
fig = px.line(temporal, x="fecha_registro", y="kg", color="tipo_residuo",
              markers=True, title="Generación mensual por tipo de residuo",
              labels={"fecha_registro": "Mes", "kg": "Residuos (kg)", "tipo_residuo": "Tipo"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("5. Relación entre tamaño del hogar y residuos")
fig = px.scatter(filtrado, x="personas_hogar", y="total_residuos_kg",
                 color="separa_residuos", size="residuos_organicos_kg",
                 hover_data=["barrio", "estrato"],
                 title="Personas en el hogar vs. generación total",
                 labels={"personas_hogar": "Personas por hogar", "total_residuos_kg": "Total (kg)"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("6. Descargar datos filtrados")
st.download_button("Descargar CSV filtrado", filtrado.to_csv(index=False).encode("utf-8-sig"),
                   file_name="residuos_filtrados.csv", mime="text/csv")
