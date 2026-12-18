
from typing import Optional

from sqlmodel import SQLModel, Field





# ¿Qué representa cada campo?
# Campo	Función
# id	Identificador del detalle.
# venta_id	Identifica a qué venta pertenece.
# producto_id	Identifica qué producto se compró.
# cantidad	Cuántas unidades se compraron.
# precio_unitario	Precio del producto al momento de la compra.
# Un detalle importante: guardamos el precio unitario en esta tabla porque el precio del producto puede cambiar en el futuro. Así conservamos el precio que tenía cuando se realizó la compra.

class DetalleVenta(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    venta_id: int = Field(foreign_key="venta.id")
    producto_id: int = Field(foreign_key="producto.id")

    cantidad: int
    precio_unitario: float
