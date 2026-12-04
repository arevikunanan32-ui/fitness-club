"""Модуль 4: Оплаты."""


class Payment:
    """Одна оплата абонемента."""

    def __init__(self, payment_id, client_id, kind, amount, pay_date):
        self.payment_id = payment_id
        self.client_id = client_id
        self.kind = kind          # вид абонемента
        self.amount = amount      # сумма
        self.pay_date = pay_date  # дата оплаты


class PaymentService:
    """Продажа абонементов и учёт оплат."""

    def __init__(self, clients):
        self.clients = clients
        self.payments = []
        self.next_id = 1

    def sell_subscription(self, client_id, kind, pay_date):
        """Клиент платит: создаём абонемент и запись об оплате."""
        sub = self.clients.add_subscription(client_id, kind, pay_date)
        payment = Payment(self.next_id, client_id, kind, sub.price, pay_date)
        self.payments.append(payment)
        self.next_id += 1
        return payment
