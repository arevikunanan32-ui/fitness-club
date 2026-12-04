"""Демонстрационные данные, чтобы программа сразу была не пустой."""
from datetime import date, datetime

from booking import BookingService
from clients import ClientStorage
from payments import PaymentService
from schedule import Schedule


def create_demo():
    """Создаёт все модули и заполняет их примерами."""
    clients = ClientStorage()
    schedule = Schedule()
    bookings = BookingService(clients, schedule)
    payments = PaymentService(clients)

    # Клиенты
    clients.add_client("Иванова Анна", "+7 900 111-11-11")
    clients.add_client("Петров Сергей", "+7 900 222-22-22")
    clients.add_client("Смирнова Ольга", "+7 900 333-33-33")

    # Оплаты (при оплате создаётся абонемент)
    payments.sell_subscription(1, "Месяц 8 занятий", date(2026, 12, 1))
    payments.sell_subscription(2, "Месяц безлимит", date(2026, 12, 1))
    payments.sell_subscription(3, "Разовое", date(2026, 12, 8))

    # Залы
    schedule.add_hall("Малый зал", 5)
    schedule.add_hall("Большой зал", 20)
    schedule.add_hall("Кардио-зал", 12)

    # Занятия
    schedule.add_class("Йога", 1, datetime(2026, 12, 8, 10, 0))
    schedule.add_class("Силовая", 2, datetime(2026, 12, 8, 18, 0))
    schedule.add_class("Кардио", 3, datetime(2026, 12, 9, 19, 0))
    schedule.add_class("Пилатес", 1, datetime(2026, 12, 10, 11, 0))

    # Несколько записей
    bookings.book(1, 1)
    bookings.book(2, 1)
    bookings.book(2, 2)
    bookings.mark_attended(1)

    return clients, schedule, bookings, payments
