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


# ==================================
# CONFIGURACIÓN
# ==================================
st.set_page_config(page_title="DataImpulso PYME", layout="wide")

st.title("📊 DataImpulso PYME")
st.caption("Sistema de Inteligencia Comercial")

# ==================================
# PLAN
# ==================================
plan = st.sidebar.selectbox("Selecciona Plan", ["Free", "Pro"])
st.sidebar.write(f"Plan activo: {plan}")

# ==================================
# CARGA MULTIPLE
# ==================================
uploaded_files = st.file_uploader(
    "Sube uno o varios archivos (Excel o CSV)",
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
        "Modo de análisis:",
        ["Analizar archivo individual",
         "Consolidar todos los archivos",
         "Comparar archivos"]
    )

    # ==================================
    # ANALISIS INDIVIDUAL
    # ==================================
    if modo == "Analizar archivo individual":

        archivo = st.selectbox("Selecciona archivo:", list(lista_df.keys()))
        df = lista_df[archivo]

    # ==================================
    # CONSOLIDAR
    # ==================================
    elif modo == "Consolidar todos los archivos":

        df = pd.concat(lista_df.values(), ignore_index=True)
        st.success("Archivos consolidados correctamente.")

    # ==================================
    # COMPARAR ARCHIVOS
    # ==================================
    elif modo == "Comparar archivos":

        comparacion = []

        for nombre, df_temp in lista_df.items():
            col_ventas_temp = detectar_columna_ventas(df_temp)

            if col_ventas_temp:
                df_temp[col_ventas_temp] = pd.to_numeric(
                    df_temp[col_ventas_temp], errors="coerce"
                )
                total = df_temp[col_ventas_temp].sum()

                comparacion.append({
                    "archivo": nombre,
                    "total_ventas": total
                })

        df_comp = pd.DataFrame(comparacion)
        df_comp["variacion_%"] = df_comp["total_ventas"].pct_change() * 100

        st.subheader("📊 Comparativa de Ventas Totales")

        fig = px.bar(
            df_comp,
            x="archivo",
            y="total_ventas",
            color="total_ventas",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📈 Variación entre archivos")
        st.dataframe(df_comp)

        if len(df_comp) > 1:
            ultima_var = df_comp["variacion_%"].iloc[-1]

            if ultima_var > 0:
                st.success(f"📈 Crecimiento del {ultima_var:.2f}% respecto al archivo anterior.")
            elif ultima_var < 0:
                st.error(f"📉 Disminución del {abs(ultima_var):.2f}% respecto al archivo anterior.")
            else:
                st.info("Sin variación significativa.")

        st.stop()

    # ==================================
    # ANALISIS GENERAL
    # ==================================
    col_ventas = detectar_columna_ventas(df)
    col_producto = detectar_columna_producto(df)
    col_fecha = detectar_columna_fecha(df)

    if not col_ventas:
        st.error("No se detectó columna válida de ventas.")
        st.stop()

    df[col_ventas] = pd.to_numeric(df[col_ventas], errors="coerce")

    kpis = calculate_kpis(df, col_ventas, col_producto)

    st.divider()
    st.subheader("📌 Panel Ejecutivo")

    c1, c2, c3, c4 = st.columns(4)

    with c1.card("Total de ventas",
                 icon=":material/payments:",
                 caption="Suma de ventas del archivo analizado"):
        st.metric("Total de ventas",
                  f"${kpis.get('total_ventas', 0):,.2f}",
                  label_visibility="collapsed")

    with c2.card("Promedio",
                 icon=":material/bar_chart:",
                 caption="Venta promedio por registro"):
        st.metric("Promedio",
                  f"${kpis.get('promedio_ventas', 0):,.2f}",
                  label_visibility="collapsed")

    with c3.card("Producto líder",
                 icon=":material/emoji_events:",
                 caption="Producto con mayor venta acumulada"):
        st.metric("Producto líder",
                  kpis.get("producto_top", "N/A"),
                  label_visibility="collapsed")

    with c4.card("Concentración",
                 icon=":material/pie_chart:",
                 caption="Peso del producto líder en el total"):
        if kpis.get("concentracion"):
            valor_concentracion = f"{kpis['concentracion'] * 100:.1f}%"
        else:
            valor_concentracion = "Sin datos"
        st.metric("Concentración", valor_concentracion,
                  label_visibility="collapsed")

    # ==================================
    # GRAFICO PRODUCTO
    # ==================================
    st.divider()
    st.subheader("📊 Ventas por Producto")

    ventas = None
    if col_producto:
        ventas = ventas_por_producto(df, col_producto, col_ventas)

        if ventas is not None:
            fig = px.bar(
                x=ventas.index,
                y=ventas.values,
                color=ventas.values,
                color_continuous_scale="Blues"
            )
            st.plotly_chart(fig, use_container_width=True)

    # ==================================
    # PROYECCIÓN PROPHET
    # ==================================
    predicciones = None

    if plan == "Pro" and col_fecha:

        st.divider()
        st.subheader("🔮 Proyección Avanzada (Prophet)")

        df[col_fecha] = pd.to_datetime(df[col_fecha])

        df_prophet = df[[col_fecha, col_ventas]].rename(
            columns={col_fecha: "ds", col_ventas: "y"}
        )

        df_prophet = df_prophet.groupby("ds").sum().reset_index()

        modelo = Prophet()
        modelo.fit(df_prophet)

        futuro = modelo.make_future_dataframe(periods=6)
        forecast = modelo.predict(futuro)

        predicciones = forecast["yhat"].tail(6).values

        fig = px.line(forecast, x="ds", y="yhat")
        st.plotly_chart(fig, use_container_width=True)

    elif plan == "Free":
        st.info("🔒 Proyección avanzada disponible en Plan Pro.")

    # ==================================
    # DIAGNOSTICO
    # ==================================
    st.divider()
    st.subheader("🧠 Diagnóstico Estratégico")

    diagnostico = generar_diagnostico_personalizado(kpis)

    for d in diagnostico:
        st.markdown(f"### {d['titulo']}")
        st.write(f"**Nivel:** {d['nivel']}")
        st.write(d["analisis"])
        st.write(f"Recomendación: {d['recomendacion']}")
        st.write(f"Impacto: {d['impacto']}")
        st.divider()

    # ==================================
    # GENERAR PDF (SOLO PRO)
    # ==================================
    if plan == "Pro":

        if st.button("📄 Generar Reporte Ejecutivo PDF"):

            filename = generar_pdf(
                kpis,
                diagnostico,
                ventas=ventas,
                proyeccion=predicciones
            )

            with open(filename, "rb") as file:
                st.download_button(
                    label="Descargar Reporte",
                    data=file,
                    file_name="reporte_ejecutivo.pdf",
                    mime="application/pdf"
                )

    else:
        st.info("🔒 Descarga de reporte disponible en Plan Pro.")
