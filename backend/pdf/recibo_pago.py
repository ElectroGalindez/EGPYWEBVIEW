"""
Generador de recibos de pago de deuda en PDF.
Módulo para generar comprobantes de pago de deudas.
"""
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from reportlab.lib.utils import ImageReader
import os
from datetime import datetime


# Contador simple global para número de deuda
DEUDA_COUNTER = 1


def generar_factura_pago_deuda(
    cliente: dict,
    productos_pagados: list,
    deuda_id: int = None,
    usuario: str = "desconocido",
    metodo_pago: str = "Efectivo",
    observaciones: str = "",
    logo_path: str = "assets/logo.png"
) -> bytes:
    """
    Genera un PDF de factura de pago de deuda para un cliente,
    duplicada en la misma hoja (una copia para el cliente y otra para archivo interno).
    
    Args:
        cliente: dict con información del cliente
        productos_pagados: lista de dicts con productos pagados {nombre, cantidad, precio_unitario}
        deuda_id: ID de la deuda (opcional, se genera automático si no se pasa)
        usuario: nombre del usuario que registra el pago
        metodo_pago: método de pago utilizado
        observaciones: observaciones adicionales
        logo_path: ruta al logo de la empresa
    
    Returns:
        bytes del PDF generado
    """
    global DEUDA_COUNTER
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    line_height = 15
    
    # ---------------- Logo ----------------
    logo = None
    if os.path.exists(logo_path):
        try:
            logo = ImageReader(logo_path)
        except Exception as e:
            print(f"No se pudo cargar el logo: {e}")
    
    # Generar número de deuda consecutivo si no se pasa
    if deuda_id is None:
        deuda_id = DEUDA_COUNTER
        DEUDA_COUNTER += 1
    
    # Fecha de pago actual
    fecha_pago = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    def draw_factura(y_offset=0):
        nonlocal c
        current_y = height - 50 - y_offset
        
        # Logo
        if logo:
            c.drawImage(logo, 40, current_y - 30, width=80, height=60, preserveAspectRatio=True)
        
        # Título
        c.setFont("Helvetica-Bold", 14)
        c.drawString(150, current_y, "COMPROBANTE DE PAGO DE DEUDA")
        
        # Info deuda
        c.setFont("Helvetica", 10)
        current_y -= 40
        c.drawString(50, current_y, f"No. de Deuda: {str(deuda_id)}")
        current_y -= line_height
        c.drawString(50, current_y, f"Fecha de Pago: {fecha_pago}")
        current_y -= line_height
        
        # Info cliente
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, current_y, "Datos del Cliente:")
        current_y -= line_height
        c.setFont("Helvetica", 10)
        c.drawString(50, current_y, f"Nombre: {cliente.get('nombre','N/A')}"); current_y -= line_height
        c.drawString(50, current_y, f"CI / Documento: {cliente.get('ci','N/A')}"); current_y -= line_height
        c.drawString(50, current_y, f"Dirección: {cliente.get('direccion','N/A')}"); current_y -= line_height
        c.drawString(50, current_y, f"Teléfono: {cliente.get('telefono','N/A')}"); current_y -= line_height
        c.drawString(50, current_y, f"Chapa: {cliente.get('chapa','N/A')}"); current_y -= line_height + 10
        
        # Tabla productos
        table_y = current_y
        table_data = [["Producto", "Cantidad", "Precio Unitario", "Monto Pagado"]]
        total_pagado = 0
        for p in productos_pagados:
            cantidad = float(p.get("cantidad") or 0)
            precio = float(p.get("precio_unitario") or 0)
            subtotal = cantidad * precio
            total_pagado += subtotal
            table_data.append([p.get("nombre",""), str(int(cantidad)), f"${precio:.2f}", f"${subtotal:.2f}"])
        
        table = Table(table_data, colWidths=[200, 80, 100, 100])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.gray),
            ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
            ('ALIGN',(1,1),(-1,-1),'CENTER'),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold')
        ]))
        table.wrapOn(c, 50, table_y - 20)
        table.drawOn(c, 50, table_y - len(table_data)*18)
        
        # Totales
        c.drawString(50, table_y - len(table_data)*18 - 20, f"Total Pagado: ${total_pagado:.2f}")
        c.drawString(50, table_y - len(table_data)*18 - 40, f"Método de pago: {metodo_pago or 'N/A'}")
        if observaciones:
            c.drawString(50, table_y - len(table_data)*18 - 60, f"Observaciones: {observaciones}")
        
        # Firmas
        firma_y = table_y - len(table_data)*18 - 100
        c.drawString(50, firma_y, "__________________________")
        c.drawString(50, firma_y - 12, "Firma Cliente")
        c.drawString(320, firma_y, "__________________________")
        c.drawString(320, firma_y - 12, "Firma Vendedor / Responsable")
    
    # ---------------- Dibujar dos facturas en la misma hoja ----------------
    draw_factura(y_offset=0)
    c.setStrokeColor(colors.gray)
    c.setLineWidth(1)
    c.line(40, height/2, width-40, height/2)  # línea divisoria
    draw_factura(y_offset=height/2)
    
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.getvalue()
