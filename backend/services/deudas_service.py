"""
Service para deudas.
Orquesta la lógica de negocio relacionada con deudas y pagos.
NO contiene SQL - todo pasa por repositories.
"""
from typing import Dict, Any, Optional, List
from backend.repositories import (
    list_debts,
    get_debt,
    create_debt,
    update_debt_estado,
    delete_debt,
    debts_by_client,
    update_debt_detalle,
    get_debt_total_restante,
    list_detalle_deudas,
    get_client,
    update_debt as repo_update_debt_cliente
)
from backend.repositories.ventas_repository import get_sale, update_sale_pagado
from backend.unit_of_work import UnitOfWork
from backend.logs import registrar_log


def listar_deudas() -> List[Dict[str, Any]]:
    """Lista todas las deudas."""
    return list_debts()


def obtener_deuda(deuda_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene una deuda con sus detalles."""
    return get_debt(deuda_id)


def crear_deuda(
    cliente_id: int,
    venta_id: Optional[int] = None,
    productos: Optional[List[Dict]] = None,
    monto_total: float = 0.0,
    estado: str = "pendiente",
    descripcion: Optional[str] = None,
    usuario: Optional[str] = None
) -> int:
    """
    Crea una nueva deuda con sus detalles por producto.
    Actualiza la deuda total del cliente.
    """
    with UnitOfWork() as uow:
        # Crear deuda
        deuda_id = create_debt(
            cliente_id=cliente_id,
            venta_id=venta_id,
            productos=productos,
            monto_total=monto_total,
            estado=estado,
            descripcion=descripcion,
            session=uow.connection
        )
        
        # Actualizar deuda del cliente
        repo_update_debt_cliente(cliente_id, monto_total, session=uow.connection)
        
        # Registrar log
        if usuario:
            registrar_log(usuario, "crear_deuda", {
                "deuda_id": deuda_id,
                "cliente_id": cliente_id,
                "monto_total": monto_total
            })
    
    return deuda_id


def pagar_deuda_producto(
    deuda_id: int,
    producto_id: int,
    monto_pago: float,
    usuario: Optional[str] = None
) -> Dict[str, Any]:
    """
    Registra un pago parcial o total de un producto en una deuda.
    Actualiza el estado de la deuda según corresponda.
    """
    deuda = get_debt(deuda_id)
    if not deuda:
        raise KeyError(f"Deuda {deuda_id} no encontrada")
    
    detalle = next(
        (d for d in deuda.get("detalles", []) if d.get("producto_id") == producto_id), 
        None
    )
    if not detalle:
        raise KeyError(f"Producto {producto_id} no encontrado en la deuda {deuda_id}")
    
    precio_unitario = float(detalle["precio_unitario"])
    cantidad_pagada = monto_pago / precio_unitario
    nueva_cantidad = max(float(detalle["cantidad"]) - cantidad_pagada, 0)
    nuevo_estado_det = "pagado" if nueva_cantidad == 0 else "pendiente"
    
    with UnitOfWork() as uow:
        # Actualizar detalle
        update_debt_detalle(
            detalle_id=detalle["id"],
            cantidad=nueva_cantidad,
            estado=nuevo_estado_det,
            session=uow.connection
        )
        
        # Calcular total restante y actualizar estado de deuda
        total_restante = get_debt_total_restante(deuda_id, session=uow.connection)
        estado_deuda = "pagada" if total_restante <= 0 else "pendiente"
        update_debt_estado(deuda_id, estado_deuda, session=uow.connection)
        
        # Actualizar venta asociada si existe
        if total_restante <= 0:
            venta_id = deuda.get("venta_id")
            if venta_id:
                venta = get_sale(venta_id)
                if venta:
                    # Marcar venta como pagada
                    update_sale_pagado(venta_id, venta["total"], session=uow.connection)
                    
                    # Actualizar observaciones
                    from backend.services.ventas_service import editar_venta_extra
                    editar_venta_extra(
                        sale_id=venta_id,
                        observaciones=venta.get("observaciones"),
                        usuario=usuario
                    )
        
        # Registrar log
        if usuario:
            registrar_log(usuario, "pagar_deuda_producto", {
                "deuda_id": deuda_id,
                "producto_id": producto_id,
                "monto_pago": monto_pago,
                "estado_deuda": estado_deuda
            })
    
    return {"detalle": detalle, "estado_deuda": estado_deuda}


def deudas_por_cliente(cliente_id: int) -> List[Dict[str, Any]]:
    """Lista todas las deudas de un cliente."""
    return debts_by_client(cliente_id)


def eliminar_deuda(deuda_id: int, usuario: Optional[str] = None) -> bool:
    """
    Elimina una deuda y revierte la deuda del cliente.
    """
    deuda = get_debt(deuda_id)
    if not deuda:
        return False
    
    with UnitOfWork() as uow:
        # Revertir deuda del cliente
        repo_update_debt_cliente(
            deuda["cliente_id"], 
            -float(deuda["monto_total"]),
            session=uow.connection
        )
        
        # Eliminar deuda y detalles
        delete_debt(deuda_id, session=uow.connection)
        
        # Registrar log
        if usuario:
            registrar_log(usuario, "eliminar_deuda", {
                "deuda_id": deuda_id,
                "cliente_id": deuda["cliente_id"],
                "monto_total": deuda["monto_total"]
            })
    
    return True


def listar_detalle_deudas() -> List[Dict[str, Any]]:
    """Lista todos los detalles de deudas."""
    return list_detalle_deudas()


def clientes_con_deuda() -> List[Dict[str, Any]]:
    """Lista clientes con deudas pendientes."""
    from backend.repositories import clients_with_pending_debts
    return clients_with_pending_debts()
