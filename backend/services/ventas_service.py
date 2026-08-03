"""
Service para ventas.
Orquesta la lógica de negocio relacionada con ventas.
NO contiene SQL - todo pasa por repositories.
"""
from typing import Dict, Any, Optional, List
from backend.repositories import (
    list_sales,
    get_sale,
    create_sale,
    update_sale_extra,
    delete_sale,
    update_sale_pagado,
    sales_to_dict,
    get_product,
    adjust_stock,
    increment_stock as repo_increment_stock
)
from backend.unit_of_work import UnitOfWork
from backend.logs import registrar_log


def listar_ventas() -> List[Dict[str, Any]]:
    """Lista todas las ventas."""
    return list_sales()


def obtener_venta(sale_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene una venta por ID."""
    return get_sale(sale_id)


def registrar_venta(
    cliente_id: str,
    total: float,
    pagado: float,
    usuario: str,
    tipo_pago: str,
    productos: Optional[List[Dict]] = None,
    observaciones: Optional[str] = None,
    vendedor: Optional[str] = None,
    telefono_vendedor: Optional[str] = None,
    chofer: Optional[str] = None,
    chapa: Optional[str] = None
) -> Dict[str, Any]:
    """
    Registra una nueva venta de manera atómica:
    1. Valida stock disponible
    2. Descuenta productos del inventario
    3. Registra la venta
    4. Registra log de auditoría
    
    Todo en una transacción atómica.
    """
    total = float(total)
    pagado = float(pagado)
    
    with UnitOfWork() as uow:
        # Validar y descontar stock de productos
        if productos:
            for item in productos:
                prod_id = item.get("id_producto") or item.get("id")
                cantidad_vendida = float(item.get("cantidad", 0))
                
                # Obtener producto actual
                producto = get_product(prod_id)
                if not producto:
                    raise ValueError(f"Producto con ID {prod_id} no encontrado")
                
                stock_actual = float(producto.get("cantidad", 0))
                
                if cantidad_vendida > stock_actual:
                    raise ValueError(
                        f"Stock insuficiente para {producto.get('nombre')}. "
                        f"Disponible: {stock_actual}, solicitado: {cantidad_vendida}"
                    )
                
                # Descontar stock
                adjust_stock(prod_id, -int(cantidad_vendida), session=uow.connection)
        
        # Crear la venta
        venta = create_sale(
            cliente_id=cliente_id,
            total=total,
            pagado=pagado,
            usuario=usuario,
            tipo_pago=tipo_pago,
            productos=productos,
            observaciones=observaciones,
            vendedor=vendedor,
            telefono_vendedor=telefono_vendedor,
            chofer=chofer,
            chapa=chapa,
            session=uow.connection
        )
        
        # Registrar log
        registrar_log(
            usuario,
            "registrar_venta",
            {
                "venta_id": venta["id"],
                "cliente_id": cliente_id,
                "total": total,
                "pagado": pagado,
                "saldo": venta["saldo"]
            }
        )
    
    return venta


def editar_venta_extra(
    sale_id: str,
    observaciones: Optional[str] = None,
    vendedor: Optional[str] = None,
    telefono_vendedor: Optional[str] = None,
    chofer: Optional[str] = None,
    chapa: Optional[str] = None,
    usuario: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Actualiza campos extra de una venta."""
    with UnitOfWork() as uow:
        updated = update_sale_extra(
            sale_id=sale_id,
            observaciones=observaciones,
            vendedor=vendedor,
            telefono_vendedor=telefono_vendedor,
            chofer=chofer,
            chapa=chapa,
            session=uow.connection
        )
        
        if updated:
            registrar_log(usuario or "sistema", "editar_venta_extra", dict(updated))
    
    return updated


def eliminar_venta(sale_id: str, usuario: Optional[str] = None) -> bool:
    """
    Elimina una venta y devuelve los productos al stock.
    """
    # Obtener venta para recuperar productos
    venta = get_sale(sale_id)
    if not venta:
        return False
    
    with UnitOfWork() as uow:
        # Devolver productos al stock
        for item in venta.get("productos_vendidos", []):
            repo_increment_stock(
                item["id_producto"], 
                item["cantidad"],
                session=uow.connection
            )
        
        # Eliminar la venta
        delete_sale(sale_id, session=uow.connection)
        
        # Registrar log
        registrar_log(
            usuario or "sistema", 
            "eliminar_venta", 
            {"venta_id": sale_id, "total": venta.get("total")}
        )
    
    return True


def listar_ventas_dict() -> Dict[str, Any]:
    """Devuelve diccionario de ventas para UI."""
    return sales_to_dict()
