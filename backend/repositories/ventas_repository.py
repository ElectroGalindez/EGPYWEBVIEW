"""
Repository para ventas.
Todo acceso a la tabla 'ventas' pasa por aquí.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy import text
import json
from backend.database import engine


def list_sales() -> List[Dict[str, Any]]:
    """Lista todas las ventas ordenadas por fecha descendente."""
    query = text("SELECT * FROM ventas ORDER BY fecha DESC")
    with engine.connect() as conn:
        resultados = conn.execute(query).mappings().all()
    
    ventas_list = []
    for r in resultados:
        productos_vendidos = r.get("productos_vendidos") or "[]"
        if isinstance(productos_vendidos, str):
            try:
                productos_vendidos = json.loads(productos_vendidos)
            except json.JSONDecodeError:
                productos_vendidos = []
        
        r_dict = dict(r)
        r_dict["productos_vendidos"] = productos_vendidos
        ventas_list.append(r_dict)
    
    return ventas_list


def get_sale(sale_id: str) -> Optional[Dict[str, Any]]:
    """Devuelve una venta por su ID."""
    query = text("SELECT * FROM ventas WHERE id = :id")
    with engine.connect() as conn:
        result = conn.execute(query, {"id": sale_id}).mappings().first()
    
    if result:
        r = dict(result)
        productos = r.get("productos_vendidos")
        
        # Solo hacer json.loads si es string
        if isinstance(productos, str):
            try:
                r["productos_vendidos"] = json.loads(productos)
            except json.JSONDecodeError:
                r["productos_vendidos"] = []
        else:
            # Si ya es lista/dict, dejarlo como está
            r["productos_vendidos"] = productos or []
        
        return r
    
    return None


def create_sale(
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
    chapa: Optional[str] = None,
    session=None
) -> Dict[str, Any]:
    """
    Registra una nueva venta.
    Devuelve la venta creada con sus datos.
    """
    fecha = datetime.now()
    total = float(total)
    pagado = float(pagado)
    saldo = total - pagado
    
    productos_data = []
    
    # Procesar productos
    if productos:
        for item in productos:
            prod_id = item.get("id_producto") or item.get("id")
            cantidad_vendida = float(item.get("cantidad", 0))
            precio_unitario = float(item.get("precio_unitario", 0))
            subtotal = cantidad_vendida * precio_unitario
            
            productos_data.append({
                "id_producto": prod_id,
                "nombre": item.get("nombre"),
                "cantidad": cantidad_vendida,
                "precio_unitario": precio_unitario,
                "subtotal": subtotal
            })
    
    query = text("""
        INSERT INTO ventas 
        (cliente_id, total, pagado, saldo, usuario, tipo_pago, fecha, productos_vendidos, observaciones, vendedor, telefono_vendedor, chofer, chapa)
        VALUES 
        (:cliente_id, :total, :pagado, :saldo, :usuario, :tipo_pago, :fecha, :productos_vendidos, :observaciones, :vendedor, :telefono_vendedor, :chofer, :chapa)
        RETURNING *
    """)
    
    params = {
        "cliente_id": cliente_id,
        "total": total,
        "pagado": pagado,
        "saldo": saldo,
        "usuario": usuario,
        "tipo_pago": tipo_pago,
        "fecha": fecha,
        "productos_vendidos": json.dumps(productos_data),
        "observaciones": observaciones,
        "vendedor": vendedor,
        "telefono_vendedor": telefono_vendedor,
        "chofer": chofer,
        "chapa": chapa
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    venta = result.mappings().first()
    return {
        "id": venta["id"],
        "cliente_id": venta["cliente_id"],
        "total": venta["total"],
        "pagado": venta["pagado"],
        "saldo": venta["saldo"],
        "usuario": venta["usuario"],
        "tipo_pago": venta["tipo_pago"],
        "fecha": venta["fecha"],
        "productos_vendidos": productos_data
    }


def update_sale_extra(
    sale_id: str,
    observaciones: Optional[str] = None,
    vendedor: Optional[str] = None,
    telefono_vendedor: Optional[str] = None,
    chofer: Optional[str] = None,
    chapa: Optional[str] = None,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza campos extra de una venta (observaciones, vendedor, chofer, etc.)."""
    query = text("""
        UPDATE ventas
        SET observaciones = COALESCE(:observaciones, observaciones),
            vendedor = COALESCE(:vendedor, vendedor),
            telefono_vendedor = COALESCE(:telefono_vendedor, telefono_vendedor),
            chofer = COALESCE(:chofer, chofer),
            chapa = COALESCE(:chapa, chapa)
        WHERE id = :id
        RETURNING *
    """)
    
    params = {
        "id": sale_id,
        "observaciones": observaciones,
        "vendedor": vendedor,
        "telefono_vendedor": telefono_vendedor,
        "chofer": chofer,
        "chapa": chapa
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def delete_sale(sale_id: str, session=None) -> bool:
    """Elimina una venta por su ID."""
    query = text("DELETE FROM ventas WHERE id = :id")
    
    if session:
        result = session.execute(query, {"id": sale_id})
    else:
        with engine.begin() as conn:
            result = conn.execute(query, {"id": sale_id})
    
    return result.rowcount > 0


def update_sale_pagado(
    sale_id: str,
    pagado: float,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza el monto pagado de una venta."""
    query = text("""
        UPDATE ventas
        SET pagado = :pagado,
            saldo = total - :pagado
        WHERE id = :id
        RETURNING *
    """)
    
    params = {"id": sale_id, "pagado": pagado}
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def sales_to_dict() -> Dict[str, Any]:
    """Devuelve un diccionario {descripcion: venta} para uso en UI."""
    ventas = list_sales()
    return {
        f"ID {v['id']} - Cliente {v['cliente_id']} - Total ${v['total']}": v 
        for v in ventas
    }
