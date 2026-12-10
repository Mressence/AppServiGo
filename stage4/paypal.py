"""PayPal Orders API v2 client for PayPal Sandbox."""
import requests
from django.conf import settings

class PayPalError(Exception):
    pass

def _config():
    client_id = getattr(settings, "PAYPAL_CLIENT_ID", "")
    secret = getattr(settings, "PAYPAL_CLIENT_SECRET", "")
    if not client_id or not secret:
        raise PayPalError("Faltan PAYPAL_CLIENT_ID y PAYPAL_CLIENT_SECRET en el archivo .env.")
    base = "https://api-m.sandbox.paypal.com" if getattr(settings, "PAYPAL_MODE", "sandbox") == "sandbox" else "https://api-m.paypal.com"
    return client_id, secret, base

def _token():
    client_id, secret, base = _config()
    try:
        response = requests.post(f"{base}/v1/oauth2/token", auth=(client_id, secret), data={"grant_type": "client_credentials"}, timeout=20)
        response.raise_for_status()
        return response.json()["access_token"], base
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise PayPalError("No se pudo autenticar con PayPal. Revisa las credenciales Sandbox y la conexión.") from exc

def create_order(payment, return_url, cancel_url):
    token, base = _token()
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{
            "reference_id": payment.reference,
            "custom_id": str(payment.pk),
            "description": "ServiGo - " + ("Suscripción " + payment.get_plan_choice_display() if payment.plan_choice else "Servicio técnico"),
            "amount": {"currency_code": "USD", "value": f"{payment.amount:.2f}"},
        }],
        "application_context": {
            "brand_name": "ServiGo",
            "landing_page": "LOGIN",
            "user_action": "PAY_NOW",
            "return_url": return_url,
            "cancel_url": cancel_url,
        },
    }
    try:
        response = requests.post(f"{base}/v2/checkout/orders", json=payload, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, timeout=25)
        response.raise_for_status()
        data = response.json()
        approval = next((link["href"] for link in data.get("links", []) if link.get("rel") == "approve"), None)
        if not approval or not data.get("id"):
            raise PayPalError("PayPal no devolvió el enlace de aprobación del pago.")
        return data["id"], approval
    except requests.RequestException as exc:
        detail = ""
        try:
            detail = response.json().get("message", "")
        except Exception:
            pass
        raise PayPalError("PayPal rechazó la creación del pedido. " + detail) from exc

def capture_order(order_id):
    token, base = _token()
    try:
        response = requests.post(f"{base}/v2/checkout/orders/{order_id}/capture", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json={}, timeout=25)
        response.raise_for_status()
        data = response.json()
        capture = data.get("purchase_units", [{}])[0].get("payments", {}).get("captures", [{}])[0]
        return data.get("status"), capture.get("id"), capture.get("amount", {}).get("value")
    except requests.RequestException as exc:
        raise PayPalError("No se pudo confirmar el pago con PayPal. Puedes volver a intentarlo desde el historial de pagos.") from exc
