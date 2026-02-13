import pandas as pd
import streamlit as st
import unicodedata
import re


# ==========================================
# LIMPIEZA DE NOMBRES DE COLUMNAS
# ==========================================
def limpiar_columnas(columnas):
    nuevas = []

    for col in columnas:
        col = str(col)
        col = col.strip().lower()

        # Quitar acentos
        col = unicodedata.normalize('NFKD', col)
        col = col.encode('ascii', 'ignore').decode('utf-8')

        # Quitar caracteres especiales
        col = re.sub(r'[^a-z0-9\s]', '', col)

        # Reemplazar espacios por _
        col = col.replace(" ", "_")

        nuevas.append(col)

    return nuevas


# ==========================================
# DETECCIÓN INTELIGENTE DE VENTAS
# ==========================================
def detectar_columna_ventas(df):

    posibles = ["ventas", "venta", "importe", "total",
                "ingresos", "sales", "revenue"]

    for col in df.columns:

        if any(p in col for p in posibles):

            # Intentar convertir a numérico
            columna_numerica = pd.to_numeric(df[col], errors="coerce")

            # Calcular qué porcentaje realmente es numérico
            porcentaje_numerico = columna_numerica.notna().mean()

            # Si al menos 70% es numérico, lo aceptamos
            if porcentaje_numerico > 0.7:
                return col

    return None


# ==========================================
# DETECCIÓN DE PRODUCTO
# ==========================================
def detectar_columna_producto(df):
    posibles = ["producto", "articulo", "item",
                "descripcion", "product", "category"]

    for col in df.columns:
        if any(p in col for p in posibles):
            return col

    return None


# ==========================================
# DETECCIÓN DE FECHA
# ==========================================
def detectar_columna_fecha(df):
    posibles = ["fecha", "date"]

    for col in df.columns:
        if any(p in col for p in posibles):
            return col

    return None


# ==========================================
# CARGA INTELIGENTE DE ARCHIVOS
# ==========================================
def load_data(uploaded_file):

    try:

        # -------- Excel --------
        if uploaded_file.name.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)

        # -------- CSV --------
        elif uploaded_file.name.endswith(".csv"):

            try:
                df = pd.read_csv(uploaded_file)

            except:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, sep=";")

        else:
            st.error("Formato no soportado. Usa .xlsx o .csv")
            return None

        # Limpieza de columnas
        df.columns = limpiar_columnas(df.columns)

        return df

    except Exception as e:
        st.error(f"Error al procesar archivo: {e}")
        return None
