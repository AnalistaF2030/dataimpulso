import pandas as pd


def calculate_kpis(df, col_ventas, col_producto):
    results = {}

    if col_ventas:
        results["total_ventas"] = df[col_ventas].sum()
        results["promedio_ventas"] = df[col_ventas].mean()

    if col_producto and col_ventas:
        ventas_producto = df.groupby(col_producto)[col_ventas].sum()
        results["producto_top"] = ventas_producto.idxmax()

        porcentaje_top = ventas_producto.max() / ventas_producto.sum()
        results["concentracion"] = porcentaje_top

    return results


def ventas_por_producto(df, col_producto, col_ventas):
    if col_producto and col_ventas:
        return df.groupby(col_producto)[col_ventas].sum()
    return None


def generar_diagnostico_personalizado(kpis):
    diagnostico = []

    # --- Diagnóstico por concentración ---
    concentracion = kpis.get("concentracion", 0)

    if concentracion > 0.7:
        diagnostico.append({
            "titulo": "Riesgo Crítico de Concentración",
            "nivel": "Alta Prioridad",
            "analisis": (
                "Más del 70% de los ingresos dependen de un solo producto. "
                "Esto expone al negocio a vulnerabilidad financiera ante cambios de mercado."
            ),
            "recomendacion": (
                "Implementar estrategia de diversificación inmediata: "
                "venta cruzada, paquetes combinados y promoción de productos secundarios."
            ),
            "impacto": "Reducción significativa del riesgo financiero en el corto plazo."
        })

    elif concentracion > 0.5:
        diagnostico.append({
            "titulo": "Dependencia Moderada de Producto",
            "nivel": "Media Prioridad",
            "analisis": (
                "Existe una concentración relevante en un producto líder. "
                "Aunque es rentable, limita la estabilidad futura."
            ),
            "recomendacion": (
                "Diseñar campañas de impulso para productos con menor participación."
            ),
            "impacto": "Mejor equilibrio del portafolio comercial."
        })

    # --- Diagnóstico por ventas promedio ---
    promedio = kpis.get("promedio_ventas", 0)

    if promedio < 1000:
        diagnostico.append({
            "titulo": "Ticket Promedio Bajo",
            "nivel": "Alta Prioridad",
            "analisis": (
                "El ingreso promedio por transacción es bajo. "
                "Esto puede indicar precios subvaluados o baja estrategia de upselling."
            ),
            "recomendacion": (
                "Revisar estructura de precios, introducir combos estratégicos "
                "y capacitar al equipo en venta incremental."
            ),
            "impacto": "Incremento potencial del 10% al 20% en ingresos mensuales."
        })

    elif promedio < 3000:
        diagnostico.append({
            "titulo": "Oportunidad de Optimización de Ticket",
            "nivel": "Media Prioridad",
            "analisis": (
                "Existe margen para incrementar el valor promedio por cliente."
            ),
            "recomendacion": (
                "Aplicar estrategias de fidelización y promociones escalonadas."
            ),
            "impacto": "Mejora progresiva del margen comercial."
        })

    return diagnostico
