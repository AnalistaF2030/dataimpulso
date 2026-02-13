from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Frame
from reportlab.pdfgen import canvas
from datetime import datetime
from io import BytesIO
import matplotlib.pyplot as plt
import os


# ===============================
# HEADER / FOOTER
# ===============================
def add_page_number(canvas, doc):
    canvas.saveState()
    width, height = letter

    canvas.setFont("Helvetica", 9)
    canvas.drawString(40, height - 40, "DataImpulso PYME - Informe Ejecutivo")
    canvas.drawRightString(width - 40, 30, f"Página {doc.page}")
    canvas.restoreState()


# ===============================
# GENERAR PDF PROFESIONAL
# ===============================
def generar_pdf(kpis, diagnostico, ventas=None, proyeccion=None, filename="reporte_ejecutivo.pdf"):

    doc = SimpleDocTemplate(filename, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # ===============================
    # PORTADA
    # ===============================
    logo_path = "assets/logo.png"

    elements.append(Spacer(1, 2 * inch))

    if os.path.exists(logo_path):
        elements.append(Image(logo_path, width=200, height=100))
        elements.append(Spacer(1, 0.5 * inch))

    elements.append(Paragraph("<b>INFORME EJECUTIVO</b>", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))

    fecha_actual = datetime.now().strftime("%d de %B de %Y")
    elements.append(Paragraph(f"Fecha: {fecha_actual}", styles["Normal"]))
    elements.append(PageBreak())

    # ===============================
    # SECCIÓN KPIs
    # ===============================
    elements.append(Paragraph("<b>Resumen Ejecutivo</b>", styles["Heading1"]))
    elements.append(Spacer(1, 0.4 * inch))

    data = [
        ["Indicador", "Valor"],
        ["Total Ventas", f"${kpis.get('total_ventas',0):,.2f}"],
        ["Promedio Ventas", f"${kpis.get('promedio_ventas',0):,.2f}"],
        ["Producto Líder", str(kpis.get("producto_top","N/A"))],
        ["Concentración", f"{kpis.get('concentracion',0)*100:.2f}%"]
    ]

    table = Table(data, colWidths=[250, 200])

    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F3057")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 0.7 * inch))

    # ===============================
    # GRÁFICO
    # ===============================
    if ventas is not None:

        buffer = BytesIO()

        plt.figure(figsize=(6,4))
        ventas.plot(kind="bar")
        plt.title("Distribución de Ventas por Producto")
        plt.tight_layout()
        plt.savefig(buffer, format='png')
        plt.close()

        buffer.seek(0)

        elements.append(Paragraph("<b>Análisis de Distribución</b>", styles["Heading2"]))
        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Image(buffer, width=400, height=250))
        elements.append(Spacer(1, 0.6 * inch))

    # ===============================
    # PROYECCIÓN
    # ===============================
    if proyeccion is not None:

        elements.append(Paragraph("<b>Proyección Financiera</b>", styles["Heading2"]))
        elements.append(Spacer(1, 0.3 * inch))

        data_proj = [["Periodo", "Proyección Estimada"]]

        for i, valor in enumerate(proyeccion, start=1):
            data_proj.append([str(i), f"${valor:,.2f}"])

        tabla_proj = Table(data_proj, colWidths=[200, 200])

        tabla_proj.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#00587A")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ]))

        elements.append(tabla_proj)
        elements.append(Spacer(1, 0.6 * inch))

    # ===============================
    # DIAGNÓSTICO
    # ===============================
    elements.append(Paragraph("<b>Diagnóstico Estratégico</b>", styles["Heading1"]))
    elements.append(Spacer(1, 0.4 * inch))

    if diagnostico:
        for d in diagnostico:
            elements.append(Paragraph(f"<b>{d['titulo']}</b>", styles["Heading2"]))
            elements.append(Spacer(1, 0.2 * inch))

            elements.append(Paragraph(f"<b>Nivel:</b> {d['nivel']}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Análisis:</b> {d['analisis']}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Recomendación:</b> {d['recomendacion']}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Impacto:</b> {d['impacto']}", styles["Normal"]))
            elements.append(Spacer(1, 0.5 * inch))
    else:
        elements.append(Paragraph("No se detectaron riesgos críticos.", styles["Normal"]))

    elements.append(Spacer(1, 1 * inch))
    elements.append(Paragraph(
        "Este informe fue generado automáticamente por la plataforma DataImpulso PYME.",
        styles["Normal"]
    ))

    doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)

    return filename
