# DataImpulso PYME

Es una aplicación en Streamlit que hice para analizar ventas de
pequeñas y medianas empresas a partir de archivos de Excel o CSV.

La idea es sencilla: muchas PYMES ya tienen sus ventas en una hoja
de cálculo, pero no siempre es fácil sacar conclusiones de ahí.
Con esta herramienta se sube el archivo y se obtiene un resumen
con los indicadores principales, gráficas por producto y algunas
observaciones sobre cómo se están comportando las ventas.

## Qué se puede hacer

- Subir uno o varios archivos (.xlsx o .csv) y analizarlos por
  separado, juntos o compararlos entre sí.
- Ver ventas totales, promedio, producto que más vende y qué tan
  concentradas están las ventas.
- Revisar las ventas por producto con gráficas.
- Obtener un diagnóstico con recomendaciones.
- En la versión Pro, proyectar ventas con Prophet y descargar un
  reporte en PDF.

La aplicación intenta detectar sola las columnas de ventas,
producto y fecha, aunque el archivo no siempre viene ordenado
de la misma forma.

## Tecnologías

Python, Streamlit, Pandas, NumPy, Plotly, Prophet y ReportLab.

## Para ejecutarlo

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Autor

David. Ingeniero en Gestión Empresarial y Maestro en Ingeniería
Administrativa. Doy clases y me interesa aplicar el análisis de
datos a problemas de gestión en PYMES.
