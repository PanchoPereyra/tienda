
from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from database import get_session
from models.producto import Producto


# ¿Que hace cada instrucción?
# - APIRouter: permite organizar las rutas en archivos separados.
# - Depends: permite que FastAPI utilice una dependencia.
# - Session: representa la sesión de conexión con PostgreSQL.
# - select(Producto): prepara una consulta para obtener los productos.
# - session.exec(consulta): ejecuta la consulta.
# - .all(): devuelve todos los resultados.
# - prefix="/productos": establece que las rutas de este archivo comienzan con /productos.
# - tags=["Productos"]: agrupa este endpoint en la documentación de Swagger.


router = APIRouter(
    prefix="/productos",
    tags=["Productos"]
)


@router.get("/")
def listar_productos(session: Session = Depends(get_session)):
    consulta = select(Producto)
    productos = session.exec(consulta).all()

    return productos


# *************************************************************************************************************
# ¿Qué hace cada instrucción?
# - @router.post("/"): define una ruta que permite crear productos.
# - producto: Producto: recibe los datos del producto en formato JSON y los valida usando nuestro modelo.
# - session.add(producto): agrega el producto a la sesión.
# - session.commit(): confirma los cambios y guarda el registro en PostgreSQL.
# - session.refresh(producto): actualiza el objeto con los datos generados por la base de datos, por ejemplo el ID.
# - return producto: devuelve el producto creado.

@router.post("/")
def crear_producto(producto: Producto, session: Session = Depends(get_session)):
    session.add(producto)
    session.commit()
    session.refresh(producto)

    return producto


# *************************************************************************************************************
# ¿Qué hace este código?
# - /{producto_id}: permite recibir el ID del producto desde la URL.
# - producto_id: int: indica que ese valor debe ser un número entero.
# - session.get(Producto, producto_id): busca el producto por su clave primaria.
# - if producto is None: comprueba si el producto existe.
# - return producto: devuelve el registro encontrado.

@router.get("/{producto_id}")
def obtener_producto(
    producto_id: int,
    session: Session = Depends(get_session)
):
    producto = session.get(Producto, producto_id)

    if producto is None:
        return {"error": "Producto no encontrado"}

    return producto


# *************************************************************************************************************
# ¿Qué estamos haciendo?
# 1. Buscamos el producto por su ID.
# 2. Comprobamos que exista.
# 3. Reemplazamos sus datos por los que recibimos.
# 4. Guardamos los cambios en PostgreSQL.
# 5. Devolvemos el producto actualizado.

@router.put("/{producto_id}")
def modificar_producto(
    producto_id: int,
    datos: Producto,
    session: Session = Depends(get_session)
):
    producto = session.get(Producto, producto_id)

    if producto is None:
        return {"error": "Producto no encontrado"}

    producto.nombre = datos.nombre
    producto.descripcion = datos.descripcion
    producto.precio = datos.precio
    producto.stock = datos.stock
    producto.activo = datos.activo

    session.add(producto)
    session.commit()
    session.refresh(producto)

    return producto


# *************************************************************************************************************
# ¿Qué hace cada instrucción?
# - @router.delete: define una ruta para eliminar un producto.
# - session.get(): busca el producto por su ID.
# - session.delete(): marca el registro para eliminarlo.
# - session.commit(): confirma la eliminación en PostgreSQL.
# - return: devuelve un mensaje indicando que se eliminó.

@router.delete("/{producto_id}")
def eliminar_producto(
    producto_id: int,
    session: Session = Depends(get_session)
):
    producto = session.get(Producto, producto_id)

    if producto is None:
        return {"error": "Producto no encontrado"}

    session.delete(producto)
    session.commit()

    return {"mensaje": "Producto eliminado correctamente"}
