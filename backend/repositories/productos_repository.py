"""
Repository para productos.
Todo acceso a la tabla 'productos' pasa por aquí.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from backend.database import engine


def list_products() -> List[Dict[str, Any]]:
    """Lista todos los productos ordenados por nombre."""
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM productos ORDER BY nombre"))
        return [dict(r._mapping) for r in result]


def get_product(producto_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene un producto por ID."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM productos WHERE id = :id"), 
            {"id": producto_id}
        )
        row = result.first()
        return dict(row._mapping) if row else None


def create_product(
    nombre: str,
    precio: float,
    cantidad: int,
    categoria_id: str,
    session=None
) -> Dict[str, Any]:
    """Crea un nuevo producto."""
    query = text("""
        INSERT INTO productos (nombre, precio, cantidad, categoria_id)
        VALUES (:nombre, :precio, :cantidad, :categoria_id)
        RETURNING *
    """)
    
    params = {
        "nombre": nombre.strip(),
        "precio": precio,
        "cantidad": cantidad,
        "categoria_id": categoria_id
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    return dict(result.mappings().first())


def update_product(
    producto_id: str,
    nombre: Optional[str] = None,
    precio: Optional[float] = None,
    cantidad: Optional[int] = None,
    categoria_id: Optional[str] = None,
    session=None
) -> Optional[Dict[str, Any]]:
    """Actualiza un producto existente."""
    # Obtener producto actual si no se proporcionan todos los campos
    if any(v is None for v in [nombre, precio, cantidad, categoria_id]):
        current = get_product(producto_id)
        if not current:
            raise ValueError(f"Producto {producto_id} no encontrado")
        nombre = nombre if nombre is not None else current["nombre"]
        precio = precio if precio is not None else current["precio"]
        cantidad = cantidad if cantidad is not None else current["cantidad"]
        categoria_id = categoria_id if categoria_id is not None else current["categoria_id"]
    
    query = text("""
        UPDATE productos
        SET nombre = :nombre,
            precio = :precio,
            cantidad = :cantidad,
            categoria_id = :categoria_id
        WHERE id = :id
        RETURNING *
    """)
    
    params = {
        "id": producto_id,
        "nombre": nombre.strip() if nombre else "",
        "precio": precio,
        "cantidad": cantidad,
        "categoria_id": categoria_id
    }
    
    if session:
        result = session.execute(query, params)
    else:
        with engine.begin() as conn:
            result = conn.execute(query, params)
    
    updated = result.mappings().first()
    return dict(updated) if updated else None


def delete_product(producto_id: str, session=None) -> bool:
    """Elimina un producto por ID."""
    query = text("DELETE FROM productos WHERE id = :id")
    
    if session:
        result = session.execute(query, {"id": producto_id})
    else:
        with engine.begin() as conn:
            result = conn.execute(query, {"id": producto_id})
    
    return result.rowcount > 0


def adjust_stock(
    product_id: str, 
    cantidad_delta: int,
    session=None
) -> Dict[str, Any]:
    """Ajusta el stock de un producto sumando o restando cantidad_delta."""
    # Obtener producto actual
    if session:
        result = session.execute(
            text("SELECT * FROM productos WHERE id = :id"), 
            {"id": product_id}
        )
    else:
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT * FROM productos WHERE id = :id"), 
                {"id": product_id}
            )
    
    prod = result.mappings().first()
    if not prod:
        raise ValueError(f"Producto {product_id} no encontrado")
    
    nuevo_stock = prod["cantidad"] + cantidad_delta
    if nuevo_stock < 0:
        raise ValueError(f"Stock insuficiente para {prod['nombre']}")
    
    # Actualizar stock
    update_query = text(
        "UPDATE productos SET cantidad = :cantidad WHERE id = :id"
    )
    
    if session:
        session.execute(update_query, {"cantidad": nuevo_stock, "id": product_id})
    else:
        with engine.begin() as conn:
            conn.execute(update_query, {"cantidad": nuevo_stock, "id": product_id})
    
    return {**dict(prod), "cantidad": nuevo_stock}


def increment_stock(producto_id: str, cantidad: float, session=None) -> Dict[str, Any]:
    """Aumenta la cantidad de stock de un producto."""
    producto = get_product(producto_id)
    if not producto:
        raise ValueError(f"Producto con ID {producto_id} no encontrado")
    
    nuevo_stock = float(producto.get("cantidad", 0)) + float(cantidad)
    return update_product(
        producto_id,
        nombre=producto["nombre"],
        cantidad=nuevo_stock,
        precio=producto["precio"],
        session=session
    )


def decrement_stock(producto_id: str, cantidad: float, session=None) -> Dict[str, Any]:
    """Disminuye la cantidad de stock de un producto."""
    return adjust_stock(producto_id, -int(cantidad), session=session)


def product_exists_by_name(nombre: str, session=None) -> bool:
    """Verifica si existe un producto con ese nombre."""
    query = text("SELECT 1 FROM productos WHERE nombre = :nombre LIMIT 1")
    
    if session:
        result = session.execute(query, {"nombre": nombre.strip()})
    else:
        with engine.connect() as conn:
            result = conn.execute(query, {"nombre": nombre.strip()})
    
    return result.first() is not None


def get_product_by_name(nombre: str) -> Optional[Dict[str, Any]]:
    """Obtiene un producto por su nombre."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM productos WHERE nombre = :nombre"),
            {"nombre": nombre.strip()}
        )
        row = result.first()
        return dict(row._mapping) if row else None


def map_products() -> Dict[str, str]:
    """Devuelve un diccionario {id: nombre} de todos los productos."""
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, nombre FROM productos"))
        return {str(row["id"]): row["nombre"] for row in result.mappings()}
