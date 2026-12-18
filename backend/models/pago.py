
from typing import Optional
from datetime import datetime, timezone

from sqlmodel import SQLModel, Field



# Representa un pago realizado por una venta
class Pago(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    # Venta a la que pertenece el pago
    venta_id: int = Field(foreign_key="venta.id")

    # Importe del pago
    importe: float

    # Medio de pago utilizado
    medio_pago: str

    # Estado del pago
    estado: str = "pendiente"

    # Identificador de la operación
    referencia: Optional[str] = None

    # Fecha en que se registra el pago
    fecha: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
