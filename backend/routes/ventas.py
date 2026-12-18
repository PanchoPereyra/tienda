
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel, Field
from typing import Literal

from database import get_session
from models.producto import Producto
from models.venta import Venta
from models.detalle_venta import DetalleVenta


router = APIRouter(prefix="/ventas", tags=["Ventas"])


# Representa cada producto incluido en la compra
class ProductoVenta(BaseModel):
    producto_id: int
    cantidad: int = Field(gt=0)


# cuando creemos una venta, además de enviar los productos, tendremos que enviar el correo del comprador.
# Representa los datos que recibimos para crear una venta
class CrearVenta(BaseModel):
    email_comprador: str
    productos: list[ProductoVenta]


# REGISTRAR UNA VENTA
@router.post("/")
def crear_venta(datos: CrearVenta, session: Session = Depends(get_session)):

    detalles = []
    total = 0

    # Recorremos los productos enviados en la compra
    for item in datos.productos:

        producto = session.get(Producto, item.producto_id)

        if producto is None or not producto.activo:
            raise HTTPException(
                status_code=404,
                detail=f"Producto {item.producto_id} no encontrado o inactivo"
            )

        if producto.stock < item.cantidad:
            raise HTTPException(
                status_code=400,
                detail=f"Stock insuficiente para {producto.nombre}"
            )

        subtotal = producto.precio * item.cantidad
        total += subtotal

        detalles.append(
            DetalleVenta(
                producto_id=producto.id,
                cantidad=item.cantidad,
                precio_unitario=producto.precio
            )
        )

    # Creamos la venta
    venta = Venta(total=total, estado="pendiente")

    try:
        # Descontamos del stock las cantidades compradas
        for detalle in detalles:
            producto = session.get(Producto, detalle.producto_id)
            producto.stock -= detalle.cantidad

        # Guardamos la venta
        session.add(venta)
        session.flush()

        # Asociamos cada detalle con la venta creada
        for detalle in detalles:
            detalle.venta_id = venta.id
            session.add(detalle)

        # Confirmamos todos los cambios en la base de datos
        session.commit()
        session.refresh(venta)

        return {
            "mensaje": "Venta registrada correctamente",
            "venta_id": venta.id,
            "total": venta.total,
            "estado": venta.estado
        }

    except Exception as error:
        print("ERROR AL REGISTRAR LA VENTA:", error)
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error al registrar la venta"
        )


# LISTAR TODAS LAS VENTAS
@router.get("/")
def listar_ventas(session: Session = Depends(get_session)):

    # Consultamos todas las ventas registradas
    ventas = session.exec(select(Venta)).all()

    return ventas


# CONSULTAR UNA VENTA ESPECÍFICA
@router.get("/{venta_id}")
def obtener_venta(
    venta_id: int,
    session: Session = Depends(get_session)
):

    # Buscamos la venta por su identificador
    venta = session.get(Venta, venta_id)

    if venta is None:
        raise HTTPException(
            status_code=404,
            detail="Venta no encontrada"
        )

    # Buscamos los detalles asociados a esa venta
    detalles = session.exec(
        select(DetalleVenta).where(
            DetalleVenta.venta_id == venta_id
        )
    ).all()

    return {
        "id": venta.id,
        "fecha": venta.fecha,
        "estado": venta.estado,
        "total": venta.total,
        "detalles": detalles
    }


# CAMBIAR EL ESTADO DE UNA VENTA
@router.patch("/{venta_id}/estado")
def cambiar_estado_venta(
    venta_id: int,
    nuevo_estado: Literal["pendiente", "aprobada", "rechazada"],
    session: Session = Depends(get_session)
):

    # Buscamos la venta
    venta = session.get(Venta, venta_id)

    if venta is None:
        raise HTTPException(
            status_code=404,
            detail="Venta no encontrada"
        )

    # Actualizamos el estado
    venta.estado = nuevo_estado

    session.add(venta)
    session.commit()
    session.refresh(venta)

    return {
        "mensaje": "Estado de la venta actualizado correctamente",
        "venta_id": venta.id,
        "estado": venta.estado
    }




# ¿Qué estamos incorporando?
# 1. Buscamos los detalles de la venta.
# 2. Recorremos los productos que se compraron.
# 3. Sumamos nuevamente las cantidades al stock.
# 4. Cambiamos el estado a cancelada.
# 5. Guardamos todo en PostgreSQL.

# CANCELAR UNA VENTA
@router.patch("/{venta_id}/cancelar")
def cancelar_venta(
    venta_id: int,
    session: Session = Depends(get_session)
):

    # Buscamos la venta
    venta = session.get(Venta, venta_id)

    # Comprobamos que exista
    if venta is None:
        raise HTTPException(
            status_code=404,
            detail="Venta no encontrada"
        )

    # Solo se pueden cancelar ventas pendientes
    if venta.estado != "pendiente":
        raise HTTPException(
            status_code=400,
            detail="Solo se pueden cancelar ventas pendientes"
        )

    try:
        # Buscamos los detalles de la venta
        detalles = session.exec(
            select(DetalleVenta).where(
                DetalleVenta.venta_id == venta_id
            )
        ).all()

        # Devolvemos al stock las cantidades compradas
        for detalle in detalles:
            producto = session.get(Producto, detalle.producto_id)

            if producto is not None:
                producto.stock += detalle.cantidad
                session.add(producto)

        # Cambiamos el estado de la venta
        venta.estado = "cancelada"

        session.add(venta)
        session.commit()
        session.refresh(venta)

        return {
            "mensaje": "Venta cancelada correctamente",
            "venta_id": venta.id,
            "estado": venta.estado
        }

    except Exception as error:
        print("ERROR AL CANCELAR LA VENTA:", error)
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error al cancelar la venta"
        )
