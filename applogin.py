import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from prophet import Prophet

from modules.data_loader import (
    load_data,
    detectar_columna_ventas,
    detectar_columna_producto,
    detectar_columna_fecha
)

from modules.kpi_calculator import (
    calculate_kpis,
    ventas_por_producto,
    generar_diagnostico_personalizado
)

from modules.report_generator import generar_pdf

# ==============================
# CONFIG
# ==============================
st.set_page_config(page_title="DataImpulso", layout="wide")

# ==============================
# LOGIN SIMULADO
# ==============================
st.sidebar.title("Usuario")

usuario = st.sidebar.text_input("Usuario")
password = st.sidebar.text_input("Contraseña", type="password")

if usuario == "admin" and password == "1234":
    plan = "Pro"
else:
    plan = "Free"

st.sidebar.write(f"Plan activo: {plan}")

# ==============================
# CARGA ARCHIVOS
# ==============================
uploaded_files = st.file_uploader(
    "Sube archivos Excel o CSV",
    type=["xlsx", "csv"],
    accept_multiple_files=True
)

if uploaded_files:

    lista_df = {}

    for file in uploaded_files:
        df = load_data(file)
        if df is not None:
            lista_df[file.name] = df

    modo = st.radio(
        "Modo:",
        ["Individual", "Consolidado"]
    )

    if modo == "Individual":
        archivo = st.selectbox("Selecciona archivo:", list(lista_df.keys()))
        df = lista_df[archivo]
    else:
        df = pd.concat(lista_df.values(), ignore_index=True)
        st.success("Archivos consolidados")

    col_ventas = detectar_columna_ventas(df)
    col_producto = detectar_columna_producto(df)
    col_fecha = detectar_columna_fecha(df)

    if not col_ventas:
        st.error("No se detectó columna de ventas.")
        st.stop()

    df[col_ventas] = pd.to_numeric(df[col_ventas], errors="coerce")

    kpis = calculate_kpis(df, col_ventas, col_producto)

    st.subheader("Panel Ejecutivo")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Ventas", f"{kpis.get('total_ventas',0):,.2f}")
    c2.metric("Promedio", f"{kpis.get('promedio_ventas',0):,.2f}")
    c3.metric("Producto Top", kpis.get("producto_top","N/A"))

    # ==============================
    # PROYECCIÓN PROPHET (PRO)
    # ==============================
    if plan == "Pro" and col_fecha:

        st.subheader("Proyección Avanzada (Prophet)")

        df[col_fecha] = pd.to_datetime(df[col_fecha])

        df_prophet = df[[col_fecha, col_ventas]].rename(
            columns={col_fecha: "ds", col_ventas: "y"}
        )

        df_prophet = df_prophet.groupby("ds").sum().reset_index()

        modelo = Prophet()
        modelo.fit(df_prophet)

        futuro = modelo.make_future_dataframe(periods=6)
        forecast = modelo.predict(futuro)

        fig = px.line(forecast, x="ds", y="yhat")
        st.plotly_chart(fig, use_container_width=True)

    elif plan == "Free":
        st.warning("Proyección avanzada disponible en Plan Pro.")

    # ==============================
    # DIAGNOSTICO
    # ==============================
    st.subheader("Diagnóstico Estratégico")

    diagnostico = generar_diagnostico_personalizado(kpis)

    for d in diagnostico:
        st.markdown(f"### {d['titulo']}")
        st.write(d["analisis"])
        st.write(f"Recomendación: {d['recomendacion']}")
        st.divider()

    # ==============================
    # GENERAR PDF (PRO)
    # ==============================
    if plan == "Pro":

        if st.button("Generar Reporte PDF"):

            filename = generar_pdf(kpis, diagnostico)

            with open(filename, "rb") as file:
                st.download_button(
                    label="Descargar Reporte",
                    data=file,
                    file_name="reporte.pdf",
                    mime="application/pdf"
                )
    else:
        st.info("Descarga de reporte disponible en Plan Pro.")
