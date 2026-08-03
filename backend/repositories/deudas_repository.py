"""
Repository para deudas.
Todo acceso a las tablas 'deudas' y 'deudas_detalle' pasa por aquí.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy import text
from backend.database import engine


def list_debts() -> List[Dict[str, Any]]:
    """Lista todas las deudas ordenadas por fecha descendente."""
    query = text("SELECT * FROM deudas ORDER BY fecha DESC")
    with engine.connect() as conn:
        result = conn.execute(query)
        return [dict(row._mapping) for row in result]


def get_debt(deuda_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene una deuda con sus detalles por ID."""
    query = text("""
        SELECT d.id AS deuda_id, d.cliente_id, d.venta_id, d.monto_total, d.estado, d.fecha, d.descripcion,
               dd.id AS detalle_id, dd.producto_id, dd.cantidad, dd.precio_unitario, dd.estado AS estado_detalle
        FROM deudas d
        LEFT JOIN deudas_detalle dd ON d.id = dd.deuda_id
        WHERE d.id = :deuda_id
        ORDER BY dd.id
    """)
    
    with engine.connect() as conn:
        rows = conn.execute(query, {"deuda_id": deuda_id}).mappings().all()
        if not rows:
            return None
        
        deuda_info = dict(rows[0])
        detalles = []
        for r in rows:
            if r["detalle_id"] is not None:
                detalles.append({
                    "id": r["detalle_id"],
                    "producto_id": r["producto_id"],
                    "cantidad": r["cantidad"],
                    "precio_unitario": r["precio_unitario"],
                    "estado": r["estado_detalle"]
                })
        
        deuda_info["detalles"] = detalles
        
        # Quitar columnas repetidas de detalle
        for k in ["detalle_id", "producto_id", "cantidad", "precio_unitario", "estado_detalle"]:
            deuda_info.pop(k, None)
        
        return deuda_info


def create_debt(
    cliente_id: int,
    venta_id: Optional[int] = None,
    productos: Optional[List[Dict]] = None,
    monto_total: float = 0.0,
    estado: str = "pendiente",
    descripcion: Optional[str] = None,
    session=None
) -> int:
    """
    Crea una deuda principal y registros por producto en deudas_detalle.
    Devuelve el ID de la deuda creada.
    """
    fecha = datetime.now()
    
    if descripcion is None:
        descripcion = f"Deuda generada por venta {venta_id or 'N/A'}"
    
    # Insertar deuda principal
    query = text("""
        INSERT INTO deudas (cliente_id, venta_id, monto_total, estado, fecha, descripcion)
        VALUES (:cliente_id, :venta_id, :monto_total, :estado, :fecha, :descripcion)
        RETURNING id
    """)
    
    params = {
        "cliente_id": cliente_id,
        "venta_id": venta_id,
        "monto_total": monto_total,
        "estado": estado,
        "fecha": fecha,
        "descripcion": descripcion
    }
    
    if session:
        deuda_id = session.execute(query, params).scalar()
    else:
        with engine.begin() as conn:
            deuda_id = conn.execute(query, params).scalar()
    
    # Insertar detalles por producto
    if productos:
        for p in productos:
            detalle_query = text("""
                INSERT INTO deudas_detalle (deuda_id, producto_id, cantidad, precio_unitario, estado)
                VALUES (:deuda_id, :producto_id, :cantidad, :precio_unitario, 'pendiente')
            """)
            
            detalle_params = {
                "deuda_id": deuda_id,
                "producto_id": p["id_producto"],
                "cantidad": p["cantidad"],
                "precio_unitario": p["precio_unitario"]
            }
            
            if session:
                session.execute(detalle_query, detalle_params)
            else:
                with engine.begin() as conn:
                    conn.execute(detalle_query, detalle_params)
    
    return deuda_id


def update_debt_estado(
    deuda_id: int,
    estado: str,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza el estado de una deuda."""
    query = text("""
        UPDATE deudas
        SET estado = :estado
        WHERE id = :deuda_id
        RETURNING *
    """)
    
    params = {"deuda_id": deuda_id, "estado": estado}
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def delete_debt(deuda_id: int, session=None) -> bool:
    """Elimina una deuda y sus detalles."""
    # Primero eliminar detalles
    if session:
        session.execute(text("DELETE FROM deudas_detalle WHERE deuda_id=:id"), {"id": deuda_id})
        result = session.execute(text("DELETE FROM deudas WHERE id=:id"), {"id": deuda_id})
    else:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM deudas_detalle WHERE deuda_id=:id"), {"id": deuda_id})
            result = conn.execute(text("DELETE FROM deudas WHERE id=:id"), {"id": deuda_id})
    
    return result.rowcount > 0


def debts_by_client(cliente_id: int) -> List[Dict[str, Any]]:
    """Lista todas las deudas de un cliente con sus detalles."""
    query = text("""
        SELECT d.id AS deuda_id, d.cliente_id, d.venta_id, d.monto_total, d.estado, d.fecha, d.descripcion,
               dd.id AS detalle_id, dd.producto_id, dd.cantidad, dd.precio_unitario, dd.estado AS estado_detalle
        FROM deudas d
        LEFT JOIN deudas_detalle dd ON d.id = dd.deuda_id
        WHERE d.cliente_id = :cliente_id
        ORDER BY d.fecha DESC, dd.id
    """)
    
    with engine.connect() as conn:
        rows = conn.execute(query, {"cliente_id": cliente_id}).mappings().all()
        if not rows:
            return []
        
        deudas_map = {}
        for r in rows:
            d_id = r["deuda_id"]
            if d_id not in deudas_map:
                deudas_map[d_id] = dict(r)
                deudas_map[d_id]["detalles"] = []
            
            if r["detalle_id"] is not None:
                deudas_map[d_id]["detalles"].append({
                    "id": r["detalle_id"],
                    "producto_id": r["producto_id"],
                    "cantidad": r["cantidad"],
                    "precio_unitario": r["precio_unitario"],
                    "estado": r["estado_detalle"]
                })
        
        # Limpiar columnas repetidas de detalle
        for deuda in deudas_map.values():
            for k in ["detalle_id", "producto_id", "cantidad", "precio_unitario", "estado_detalle"]:
                deuda.pop(k, None)
        
        return list(deudas_map.values())


def update_debt_detalle(
    detalle_id: int,
    cantidad: float,
    estado: str,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza un detalle de deuda."""
    query = text("""
        UPDATE deudas_detalle
        SET cantidad = :cantidad, estado = :estado
        WHERE id = :id
        RETURNING *
    """)
    
    params = {"id": detalle_id, "cantidad": cantidad, "estado": estado}
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def get_debt_total_restante(deuda_id: int, session=None) -> float:
    """Calcula el total restante de una deuda basado en los detalles pendientes."""
    query = text("""
        SELECT SUM(cantidad * precio_unitario)
        FROM deudas_detalle
        WHERE deuda_id = :deuda_id AND estado = 'pendiente'
    """)
    
    if session:
        result = session.execute(query, {"deuda_id": deuda_id})
    else:
        with engine.connect() as conn:
            result = conn.execute(query, {"deuda_id": deuda_id})
    
    total = result.scalar() or 0
    return float(total)


def list_detalle_deudas() -> List[Dict[str, Any]]:
    """Lista todos los detalles de deudas."""
    query = text("""
        SELECT dd.id AS detalle_id, dd.deuda_id, dd.producto_id, dd.cantidad, dd.precio_unitario, dd.estado,
               d.cliente_id, d.fecha, d.monto_total, d.estado AS estado_deuda
        FROM deudas_detalle dd
        JOIN deudas d ON d.id = dd.deuda_id
        ORDER BY d.fecha DESC
    """)
    
    with engine.connect() as conn:
        return [dict(row._mapping) for row in conn.execute(query)]
