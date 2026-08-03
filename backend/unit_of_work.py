"""
Unit of Work - Patrón para manejar transacciones atómicas.
Garantiza que múltiples operaciones se ejecuten como una sola unidad atómica.
"""
from contextlib import contextmanager
from backend.database import SessionLocal


class UnitOfWork:
    """
    Context manager para manejar transacciones atómicas.
    
    Uso:
        with UnitOfWork() as uow:
            # Todas las operaciones dentro de este bloque
            # se ejecutan en la misma transacción
            repo1.some_operation(...)
            repo2.another_operation(...)
            
            # Si todo sale bien, se hace commit automáticamente
            # Si hay excepción, se hace rollback automáticamente
    """
    
    def __init__(self):
        self.session = None
    
    def __enter__(self):
        self.session = SessionLocal()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Hubo una excepción -> rollback
            self.session.rollback()
        else:
            # Todo salió bien -> commit
            try:
                self.session.commit()
            except Exception:
                self.session.rollback()
                raise
        self.session.close()
    
    @property
    def connection(self):
        """Devuelve la conexión/transacción actual."""
        return self.session


@contextmanager
def atomic():
    """
    Context manager simplificado para operaciones atómicas.
    
    Uso:
        with atomic() as session:
            session.execute(...)
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
