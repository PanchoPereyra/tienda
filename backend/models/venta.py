
from typing import Optional
from datetime import datetime, timezone

from sqlmodel import SQLModel, Field


# ¿Qué representa cada campo?
# id: Identificador de la venta.
# fecha: Momento en que se registra.
# estado: Situación actual de la compra.
# total: Importe total de la venta.

# Estados posibles:
# - pendiente: compra registrada, pago todavía sin confirmar.
# - aprobada: pago confirmado.
# - rechazada: pago rechazado.


class Venta(SQLModel, table=True):

    id: Optional[int] = Field(default=None, primary_key=True)

    # Guarda la fecha y hora actual con zona horaria UTC.
    fecha: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    estado: str = "pendiente"

    total: float = 0
