# Backend - Arquitectura por capas
# Permite importar módulos desde backend

# Database layer
from .database import engine, MetaData, get_connection

# Unit of Work
from .unit_of_work import UnitOfWork, atomic

# Repositories (Data Access Layer)
from .repositories import (
    # Productos
    list_products,
    get_product,
    create_product,
    update_product,
    delete_product,
    adjust_stock,
    increment_stock,
    decrement_stock,
    product_exists_by_name,
    get_product_by_name,
    map_products,
    
    # Clientes
    get_client,
    list_clients,
    create_client,
    update_client,
    delete_client,
    update_debt,
    get_client_by_name,
    clients_with_pending_debts,
    
    # Ventas
    list_sales,
    get_sale,
    create_sale,
    update_sale_extra,
    delete_sale,
    update_sale_pagado,
    sales_to_dict,
    
    # Deudas
    list_debts,
    get_debt,
    create_debt,
    update_debt_estado,
    delete_debt,
    debts_by_client,
    update_debt_detalle,
    get_debt_total_restante,
    list_detalle_deudas,
)

# Services (Business Logic Layer)
from .services import (
    # Clientes
    get_cliente,
    listar_clientes,
    crear_cliente,
    actualizar_cliente,
    eliminar_cliente,
    actualizar_deuda_cliente,
    editar_cliente,
    
    # Ventas
    listar_ventas,
    obtener_venta,
    registrar_venta,
    editar_venta_extra,
    eliminar_venta,
    listar_ventas_dict,
    
    # Deudas
    listar_deudas,
    obtener_deuda,
    crear_deuda,
    pagar_deuda_producto,
    deudas_por_cliente,
    eliminar_deuda,
    listar_detalle_deudas,
    clientes_con_deuda,
)

# PDF generators
from .pdf import generar_factura_pdf, generar_factura_pago_deuda

# Logs
from .logs import registrar_log, listar_logs, obtener_logs_usuario

# Utils y exceptions
from .safe_db import safe_execute
from .errors import (
    AppError,
    DatabaseConnectionError,
    DatabaseQueryError,
    NotFoundError
)
from .exceptions import (
    NotFoundError as RepoNotFoundError,
    ValidationError,
    InsufficientStockError
)
