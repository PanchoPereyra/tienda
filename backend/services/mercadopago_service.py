
import uuid
import httpx

from config import MERCADOPAGO_ACCESS_TOKEN



# ¿Qué hace esta función?
# - Recibe el número de venta, el importe, el correo del comprador y los productos.
# - Prepara los datos de la orden.
# - Se autentica con nuestro Access Token.
# - Envía la solicitud a Mercado Pago.
# - Devuelve la respuesta, que incluirá la dirección checkout_url si la orden se crea correctamente.

# Crea una orden de pago en Mercado Pago
def crear_orden_pago(
    venta_id: int,
    total: float,
    email_comprador: str,
    productos: list
):

    # Verificamos que exista el Access Token
    if not MERCADOPAGO_ACCESS_TOKEN:
        raise ValueError("No se encontró el Access Token")

    # Datos que vamos a enviar a Mercado Pago
    # - processing_mode: "manual": es el modo requerido para Checkout Pro.
    # - capture_mode: "automatic_async": es el modo de captura correspondiente.
    # - X-Idempotency-Key: está correctamente implementado.
    # - payer.email: está correctamente ubicado. 
    #   Mercado Pago Developers
    
    datos_orden = {
        "type": "online",
        "processing_mode": "manual",
        "capture_mode": "automatic_async",
        "total_amount": f"{total:.2f}",
        "external_reference": str(venta_id),
        "payer": {
            "email": email_comprador
        },
        "items": productos
    }

    # Encabezados para autenticar la solicitud
    encabezados = {
        "Authorization": f"Bearer {MERCADOPAGO_ACCESS_TOKEN}",
        "Content-Type": "application/json",
        "X-Idempotency-Key": str(uuid.uuid4())
    }

    # Enviamos la solicitud a Mercado Pago
    respuesta = httpx.post(
        "https://api.mercadopago.com/v1/orders",
        json=datos_orden,
        headers=encabezados,
        timeout=30
    )

    # Si Mercado Pago devuelve un error, lo informamos
    respuesta.raise_for_status()

    # Devolvemos la respuesta de Mercado Pago
    return respuesta.json()
