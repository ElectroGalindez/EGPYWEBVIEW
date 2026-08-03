"""
Repository para clientes.
Todo acceso a la tabla 'clientes' pasa por aquí.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from backend.database import engine


def get_client(cliente_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene un cliente por ID."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT id, nombre, telefono, ci, chapa, direccion, deuda_total FROM clientes WHERE id = :id"), 
            {"id": cliente_id}
        )
        row = result.first()
        return dict(row._mapping) if row else None


def list_clients() -> List[Dict[str, Any]]:
    """Lista todos los clientes ordenados por nombre."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT id, nombre, telefono, ci, chapa, direccion, deuda_total FROM clientes ORDER BY nombre")
        )
        return [dict(r._mapping) for r in result]


def create_client(
    nombre: str,
    telefono: Optional[str] = None,
    ci: Optional[str] = None,
    direccion: Optional[str] = None,
    chapa: Optional[str] = None,
    session=None
) -> Dict[str, Any]:
    """Crea un nuevo cliente."""
    query = text("""
        INSERT INTO clientes (nombre, telefono, ci, direccion, chapa)
        VALUES (:nombre, :telefono, :ci, :direccion, :chapa)
        RETURNING *
    """)
    
    params = {
        "nombre": nombre.strip(),
        "telefono": telefono.strip() if telefono else None,
        "ci": ci.strip() if ci else None,
        "direccion": direccion.strip() if direccion else None,
        "chapa": chapa.strip() if chapa else None
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    return dict(result.mappings().first())


def update_client(
    cliente_id: str,
    nombre: Optional[str] = None,
    telefono: Optional[str] = None,
    ci: Optional[str] = None,
    chapa: Optional[str] = None,
    direccion: Optional[str] = None,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza los datos de un cliente existente."""
    # Obtener cliente actual
    current = get_client(cliente_id)
    if not current:
        raise ValueError(f"No existe el cliente con ID {cliente_id}")
    
    # Preparar los valores nuevos, manteniendo los anteriores si no se pasan
    nombre = nombre if nombre is not None else current.get("nombre")
    telefono = telefono if telefono is not None else current.get("telefono", "")
    ci = ci if ci is not None else current.get("ci", "")
    chapa = chapa if chapa is not None else current.get("chapa", "")
    direccion = direccion if direccion is not None else current.get("direccion", "")
    
    query = text("""
        UPDATE clientes
        SET nombre = :nombre,
            telefono = :telefono,
            ci = :ci,
            chapa = :chapa,
            direccion = :direccion
        WHERE id = :id
        RETURNING *
    """)
    
    params = {
        "id": cliente_id,
        "nombre": nombre,
        "telefono": telefono,
        "ci": ci,
        "chapa": chapa,
        "direccion": direccion
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def delete_client(cliente_id: str, session=None) -> bool:
    """Elimina un cliente."""
    query = text("DELETE FROM clientes WHERE id = :id")
    
    if session:
        result = session.execute(query, {"id": cliente_id})
    else:
        with engine.begin() as conn:
            result = conn.execute(query, {"id": cliente_id})
    
    return result.rowcount > 0


def update_debt(
    cliente_id: str, 
    monto: float,
    session=None
) -> Optional[Dict[str, Any]]:
    """
    Actualiza la deuda del cliente de manera segura.
    Si monto es positivo, aumenta la deuda.
    Si monto es negativo, disminuye la deuda.
    """
    query = text("""
        UPDATE clientes
        SET deuda_total = GREATEST(deuda_total + :monto, 0)
        WHERE id = :id
        RETURNING *
    """)
    
    params = {"id": cliente_id, "monto": monto}
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def get_client_by_name(nombre: str) -> Optional[Dict[str, Any]]:
    """Obtiene un cliente por su nombre."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM clientes WHERE nombre = :nombre"),
            {"nombre": nombre.strip()}
        )
        row = result.first()
        return dict(row._mapping) if row else None


def clients_with_pending_debts() -> List[Dict[str, Any]]:
    """Lista clientes con deudas pendientes."""
    query = text("""
        SELECT DISTINCT c.id, c.nombre, c.deuda_total
        FROM clientes c
        JOIN deudas d ON c.id = d.cliente_id
        WHERE d.estado='pendiente' AND c.deuda_total>0
        ORDER BY c.nombre
    """)
    
    with engine.connect() as conn:
        result = conn.execute(query)
        return [dict(r._mapping) for r in result]
