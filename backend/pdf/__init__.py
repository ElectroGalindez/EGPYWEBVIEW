"""PDF __init__ - Exporta generadores de PDF."""

from backend.pdf.factura import generar_factura_pdf
from backend.pdf.recibo_pago import generar_factura_pago_deuda

__all__ = [
    'generar_factura_pdf',
    'generar_factura_pago_deuda'
]
