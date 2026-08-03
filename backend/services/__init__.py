"""Services __init__ - Exporta todos los services."""

from backend.services.clientes_service import (
    get_cliente,
    listar_clientes,
    crear_cliente,
    actualizar_cliente,
    eliminar_cliente,
    actualizar_deuda_cliente,
    editar_cliente
)

from backend.services.ventas_service import (
    listar_ventas,
    obtener_venta,
    registrar_venta,
    editar_venta_extra,
    eliminar_venta,
    listar_ventas_dict
)

from backend.services.deudas_service import (
    listar_deudas,
    obtener_deuda,
    crear_deuda,
    pagar_deuda_producto,
    deudas_por_cliente,
    eliminar_deuda,
    listar_detalle_deudas,
    clientes_con_deuda
)

__all__ = [
    # Clientes
    'get_cliente',
    'listar_clientes',
    'crear_cliente',
    'actualizar_cliente',
    'eliminar_cliente',
    'actualizar_deuda_cliente',
    'editar_cliente',
    
    # Ventas
    'listar_ventas',
    'obtener_venta',
    'registrar_venta',
    'editar_venta_extra',
    'eliminar_venta',
    'listar_ventas_dict',
    
    # Deudas
    'listar_deudas',
    'obtener_deuda',
    'crear_deuda',
    'pagar_deuda_producto',
    'deudas_por_cliente',
    'eliminar_deuda',
    'listar_detalle_deudas',
    'clientes_con_deuda',
]
