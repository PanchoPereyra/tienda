
from typing import Optional
from sqlmodel import SQLModel, Field


# - SQLModel: nos permite definir modelos que después se convierten en tablas.
# - table=True: indica que esta clase representa una tabla de la base de datos.
# - id: identificador único de cada producto.
# - Optional[int]: indica que puede ser un número entero o None.
# - primary_key=True: establece que id es la clave primaria.
# - nombre: str: el nombre será un texto obligatorio.
# - descripcion: es opcional.
# - precio: float: representa el precio.
# - stock: int = 0: si no indicamos stock, comienza en cero.
# - activo: bool = True: por defecto, el producto está activo.


class Producto(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    stock: int = 0
    activo: bool = True

