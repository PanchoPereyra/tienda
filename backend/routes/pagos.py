
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from typing import Literal


from models.venta import Venta
from models.pago import Pago
from models.detalle_venta import DetalleVenta
from models.producto import Producto
from database import get_session
# Esto permite que el endpoint de pagos pueda utilizar la función que creamos en mercadopago_service.py.
from services.mercadopago_service import crear_orden_pago


router = APIRouter(prefix="/pagos", tags=["Pagos"])


# Representa los datos que recibimos para registrar un pago
class CrearPago(BaseModel):
    venta_id: int
    email_comprador: str

# ¿Por qué?
# - venta_id: identifica qué venta queremos cobrar.
# - email_comprador: identifica al comprador para Mercado Pago.
# - El medio de pago lo seleccionará el comprador en la página de Mercado Pago.


# REGISTRAR UN PAGO

# REGISTRAR UN PAGO
@router.post("/")
def registrar_pago(
    datos: CrearPago,
    session: Session = Depends(get_session)
):

    # Buscamos la venta
    venta = session.get(Venta, datos.venta_id)

    if venta is None:
        raise HTTPException(
            status_code=404,
            detail="Venta no encontrada"
        )

    # Verificamos que la venta esté pendiente
    if venta.estado != "pendiente":
        raise HTTPException(
            status_code=400,
            detail="La venta no está pendiente"
        )

    # Verificamos si ya tiene un pago registrado
    pago_existente = session.exec(
        select(Pago).where(
            Pago.venta_id == venta.id
        )
    ).first()

    if pago_existente is not None:
        raise HTTPException(
            status_code=400,
            detail="La venta ya tiene un pago registrado"
        )

    # Buscamos los detalles de la venta
    detalles = session.exec(
        select(DetalleVenta).where(
            DetalleVenta.venta_id == venta.id
        )
    ).all()

    # Preparamos los productos para Mercado Pago
    productos_mp = []

    for detalle in detalles:
        producto = session.get(Producto, detalle.producto_id)

        if producto is None:
            raise HTTPException(
                status_code=404,
                detail="Producto de la venta no encontrado"
            )

        productos_mp.append({
            "title": producto.nombre,
            "unit_price": f"{detalle.precio_unitario:.2f}",
            "quantity": detalle.cantidad
        })

    # Creamos la orden de pago en Mercado Pago
    try:
        respuesta_mp = crear_orden_pago(
            venta_id=venta.id,
            total=venta.total,
            email_comprador=datos.email_comprador,
            productos=productos_mp
        )

    except Exception as error:
        print("ERROR AL CREAR ORDEN EN MERCADO PAGO:", error)

        raise HTTPException(
            status_code=502,
            detail="No se pudo crear la orden de pago"
        )

    # Registramos el pago en nuestra base de datos
    pago = Pago(
        venta_id=venta.id,
        importe=venta.total,
        medio_pago="mercado_pago",
        estado="pendiente",
        referencia=respuesta_mp.get("id")
    )

    try:
        session.add(pago)
        session.commit()
        session.refresh(pago)

    except Exception as error:
        print("ERROR AL REGISTRAR EL PAGO:", error)
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar el pago"
        )

    return {
        "mensaje": "Orden de pago creada correctamente",
        "pago_id": pago.id,
        "venta_id": venta.id,
        "importe": pago.importe,
        "estado": pago.estado,
        "orden_mercado_pago": respuesta_mp.get("id"),
        "checkout_url": respuesta_mp.get("checkout_url")
    }


# LISTAR TODOS LOS PAGOS
@router.get("/")
def listar_pagos(session: Session = Depends(get_session)):

    pagos = session.exec(select(Pago)).all()

    return pagos


# SIMULAR LA RESPUESTA DE LA PASARELA DE PAGO
@router.patch("/{pago_id}/simular")
def simular_pago(
    pago_id: int,
    resultado: Literal["aprobado", "rechazado"],
    session: Session = Depends(get_session)
):

    # Buscamos el pago
    pago = session.get(Pago, pago_id)

    if pago is None:
        raise HTTPException(
            status_code=404,
            detail="Pago no encontrado"
        )

    # Solo se pueden procesar pagos pendientes
    if pago.estado != "pendiente":
        raise HTTPException(
            status_code=400,
            detail="El pago ya fue procesado"
        )

    # Buscamos la venta relacionada
    venta = session.get(Venta, pago.venta_id)

    if venta is None:
        raise HTTPException(
            status_code=404,
            detail="Venta no encontrada"
        )

    # Verificamos que la venta siga pendiente
    # ¿Para qué sirve?
    # Imaginá que una venta fue rechazada y ya devolvimos los productos al stock. Este control impide volver a procesar otro pago asociado a esa venta y devolver el stock por segunda vez.
    if venta.estado != "pendiente":
        raise HTTPException(
            status_code=400,
            detail="La venta ya fue procesada"
        )

    # Buscamos los productos que forman parte de la venta
    detalles = session.exec(
        select(DetalleVenta).where(
            DetalleVenta.venta_id == venta.id
        )
    ).all()

    try:

        # Actualizamos el estado del pago
        pago.estado = resultado

        # Actualizamos también el estado de la venta
        venta.estado = "aprobada" if resultado == "aprobado" else "rechazada"
        # Si el pago fue rechazado, devolvemos los productos al stock
        if resultado == "rechazado":

            for detalle in detalles:

                # Buscamos el producto correspondiente
                producto = session.get(Producto, detalle.producto_id)

                if producto is not None:

                    # Devolvemos la cantidad al stock
                    producto.stock += detalle.cantidad

                    session.add(producto)

        session.add(pago)
        session.add(venta)

        session.commit()

        session.refresh(pago)
        session.refresh(venta)

        return {
            "mensaje": "Respuesta de pago simulada correctamente",
            "pago_id": pago.id,
            "estado_pago": pago.estado,
            "venta_id": venta.id,
            "estado_venta": venta.estado
        }

    except Exception as error:
        print("ERROR AL SIMULAR EL PAGO:", error)
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error al procesar el pago"
        )
