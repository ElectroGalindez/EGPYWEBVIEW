"""
Service para clientes.
Orquesta la lógica de negocio relacionada con clientes.
NO contiene SQL - todo pasa por repositories.
"""
from typing import Dict, Any, Optional, List
from backend.repositories import (
    get_client,
    list_clients,
    create_client,
    update_client,
    delete_client,
    update_debt as repo_update_debt
)
from backend.unit_of_work import UnitOfWork
from backend.logs import registrar_log


def get_cliente(cliente_id: str) -> Optional[Dict[str, Any]]:
    """Obtiene un cliente por ID."""
    return get_client(cliente_id)


def listar_clientes() -> List[Dict[str, Any]]:
    """Lista todos los clientes."""
    return list_clients()


def crear_cliente(
    nombre: str,
    telefono: Optional[str] = None,
    ci: Optional[str] = None,
    direccion: Optional[str] = None,
    chapa: Optional[str] = None,
    usuario: Optional[str] = None
) -> Dict[str, Any]:
    """
    Crea un nuevo cliente con validaciones y logging.
    """
    # Validaciones básicas
    if not nombre or not nombre.strip():
        raise ValueError("El nombre del cliente es obligatorio")
    
    with UnitOfWork() as uow:
        cliente = create_client(
            nombre=nombre,
            telefono=telefono,
            ci=ci,
            direccion=direccion,
            chapa=chapa,
            session=uow.connection
        )
        
        # Registrar log
        if usuario and isinstance(usuario, (str, int)):
            registrar_log(
                usuario=str(usuario),
                accion="crear_cliente",
                detalles={
                    "cliente_id": cliente["id"],
                    "nombre": nombre,
                    "telefono": telefono,
                    "ci": ci,
                    "direccion": direccion,
                    "chapa": chapa
                }
            )
    
    return cliente


def actualizar_cliente(
    cliente_id: str,
    nombre: Optional[str] = None,
    telefono: Optional[str] = None,
    ci: Optional[str] = None,
    chapa: Optional[str] = None,
    direccion: Optional[str] = None,
    usuario: Optional[str] = None
) -> Dict[str, Any]:
    """
    Actualiza los datos de un cliente existente.
    """
    with UnitOfWork() as uow:
        cliente = update_client(
            cliente_id=cliente_id,
            nombre=nombre,
            telefono=telefono,
            ci=ci,
            chapa=chapa,
            direccion=direccion,
            session=uow.connection
        )
        
        if not cliente:
            raise ValueError(f"No existe el cliente con ID {cliente_id}")
        
        # Registrar log
        registrar_log(usuario or "sistema", "actualizar_cliente", {
            "cliente_id": cliente_id,
            "nombre": nombre,
            "telefono": telefono,
            "ci": ci,
            "chapa": chapa,
            "direccion": direccion
        })
    
    return cliente


def eliminar_cliente(cliente_id: str, usuario: str = "sistema") -> bool:
    """
    Elimina un cliente con logging.
    """
    with UnitOfWork() as uow:
        result = delete_client(cliente_id, session=uow.connection)
        
        if result:
            registrar_log(usuario, "eliminar_cliente", {"cliente_id": cliente_id})
    
    return result


def actualizar_deuda_cliente(
    cliente_id: str,
    monto: float,
    usuario: str = "sistema"
) -> Dict[str, Any]:
    """
    Actualiza la deuda de un cliente de manera atómica.
    Si monto es positivo, aumenta la deuda.
    Si monto es negativo, disminuye la deuda.
    """
    with UnitOfWork() as uow:
        cliente = repo_update_debt(cliente_id, monto, session=uow.connection)
        
        if not cliente:
            raise ValueError(f"No existe el cliente con ID {cliente_id}")
        
        # Registrar log
        registrar_log(usuario, "actualizar_deuda_cliente", {
            "cliente_id": cliente_id,
            "monto": monto,
            "nueva_deuda": cliente.get("deuda_total", 0)
        })
    
    return cliente


def editar_cliente(
    cliente_id: str,
    nombre: Optional[str] = None,
    telefono: Optional[str] = None,
    ci: Optional[str] = None,
    chapa: Optional[str] = None,
    direccion: Optional[str] = None,
    usuario: str = "sistema"
) -> Dict[str, Any]:
    """Alias para actualizar_cliente con firma compatible."""
    return actualizar_cliente(
        cliente_id=cliente_id,
        nombre=nombre,
        telefono=telefono,
        ci=ci,
        chapa=chapa,
        direccion=direccion,
        usuario=usuario
    )
