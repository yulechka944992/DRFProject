import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_product(name: str, description: str = "") -> dict:
    """Создаёт продукт в Stripe и возвращает объект продукта."""
    return stripe.Product.create(
        name=name,
        description=description,
    )


def create_price(product_id: str, amount: int, currency: str = "rub") -> dict:
    """
    Создаёт цену для продукта.
    amount — сумма в копейках т.е. цена * 100.
    """
    return stripe.Price.create(
        product=product_id,
        unit_amount=amount,
        currency=currency,
    )


def create_checkout_session(
    price_id: str,
    success_url: str = "http://127.0.0.1:8000/payment-success/",
    cancel_url: str = "http://127.0.0.1:8000/payment-cancel/",
) -> dict:
    """Создаёт Checkout Session и возвращает объект сессии."""
    return stripe.checkout.Session.create(
        mode="payment",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
    )

def retrieve_checkout_session(session_id: str) -> dict:
    """Получает данные о Checkout Session по её ID из Stripe."""
    return stripe.checkout.Session.retrieve(session_id)
