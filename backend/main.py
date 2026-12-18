
from fastapi import FastAPI
from sqlmodel import SQLModel
from database import engine

from routes.productos import router as productos_router

# De esta manera, SQLModel conocerá las tres tablas - Productos
from models.producto import Producto
from models.venta import Venta
from models.detalle_venta import DetalleVenta

from models.pago import Pago

# Ventas
from routes.ventas import router as ventas_router
from routes.pagos import router as pagos_router


app = FastAPI()
app.include_router(productos_router)
app.include_router(ventas_router)   #Así FastAPI conocerá también nuestras rutas de ventas.
app.include_router(pagos_router)    #Así FastAPI conocerá también nuestras rutas de pagos.


# - SQLModel: administra los modelos y sus tablas.
# - Producto: registra nuestro modelo para que SQLModel lo conozca.
# - crear_tablas(): ejecuta la creación de las tablas al iniciar el servidor.
# - create_all(engine): crea las tablas que todavía no existen.

# Se ejecuta cuando arranca FastAPI
@app.on_event("startup")
def crear_tablas():
    SQLModel.metadata.create_all(engine)


@app.get("/")
def inicio():
    return {"mensaje": "Bienvenido a Tienda Educativa"}


@app.get("/probar-conexion")
def probar_conexion():
    try:
        with engine.connect() as conexion:
            return {"mensaje": "Conexion con PostgreSQL exitosa"}
    except Exception as error:
        return {"error": str(error)}
