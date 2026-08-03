"""Repository __init__ - Exporta todos los repositories."""

from backend.repositories.productos_repository import (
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
    map_products
)

from backend.repositories.clientes_repository import (
    get_client,
    list_clients,
    create_client,
    update_client,
    delete_client,
    update_debt,
    get_client_by_name,
    clients_with_pending_debts
)

from backend.repositories.ventas_repository import (
    list_sales,
    get_sale,
    create_sale,
    update_sale_extra,
    delete_sale,
    update_sale_pagado,
    sales_to_dict
)

from backend.repositories.deudas_repository import (
    list_debts,
    get_debt,
    create_debt,
    update_debt_estado,
    delete_debt,
    debts_by_client,
    update_debt_detalle,
    get_debt_total_restante,
    list_detalle_deudas
)

__all__ = [
    # Productos
    'list_products',
    'get_product',
    'create_product',
    'update_product',
    'delete_product',
    'adjust_stock',
    'increment_stock',
    'decrement_stock',
    'product_exists_by_name',
    'get_product_by_name',
    'map_products',
    
    # Clientes
    'get_client',
    'list_clients',
    'create_client',
    'update_client',
    'delete_client',
    'update_debt',
    'get_client_by_name',
    'clients_with_pending_debts',
    
    # Ventas
    'list_sales',
    'get_sale',
    'create_sale',
    'update_sale_extra',
    'delete_sale',
    'update_sale_pagado',
    'sales_to_dict',
    
    # Deudas
    'list_debts',
    'get_debt',
    'create_debt',
    'update_debt_estado',
    'delete_debt',
    'debts_by_client',
    'update_debt_detalle',
    'get_debt_total_restante',
    'list_detalle_deudas',
]
