"""Модуль 1: Клиенты и абонементы."""
from datetime import timedelta

from exceptions import ClientNotFoundError, UnknownSubscriptionError

UNLIMITED = 999  # условное число занятий для безлимитного абонемента

# Виды абонементов: название -> (цена в рублях, дней действия, число занятий)
SUBSCRIPTION_TYPES = {
    "Разовое": (500, 1, 1),
    "Месяц 8 занятий": (3000, 30, 8),
    "Месяц безлимит": (4500, 30, UNLIMITED),
}


class Client:
    """Клиент клуба."""

    def __init__(self, client_id, name, phone):
        self.client_id = client_id
        self.name = name
        self.phone = phone


class Subscription:
    """Абонемент клиента."""

    def __init__(self, client_id, kind, start):
        if kind not in SUBSCRIPTION_TYPES:
            raise UnknownSubscriptionError(f"Нет абонемента «{kind}»")
        price, days, visits = SUBSCRIPTION_TYPES[kind]
        self.client_id = client_id
        self.kind = kind
        self.price = price
        self.start = start                          # дата начала
        self.end = start + timedelta(days=days)     # дата окончания
        self.visits_left = visits                   # сколько занятий осталось

    def is_active(self, on_date):
        """Абонемент действует, если дата в его сроке и занятия не кончились."""
        return self.start <= on_date <= self.end and self.visits_left > 0


class ClientStorage:
    """Хранилище клиентов и абонементов (в памяти программы)."""

    def __init__(self):
        self.clients = {}         # номер клиента -> Client
        self.subscriptions = []   # список всех абонементов
        self.next_id = 1

    def add_client(self, name, phone):
        client = Client(self.next_id, name, phone)
        self.clients[client.client_id] = client
        self.next_id += 1
        return client

    def get_client(self, client_id):
        if client_id not in self.clients:
            raise ClientNotFoundError(f"Клиент №{client_id} не найден")
        return self.clients[client_id]

    def add_subscription(self, client_id, kind, start):
        self.get_client(client_id)  # проверяем, что клиент существует
        sub = Subscription(client_id, kind, start)
        self.subscriptions.append(sub)
        return sub

    def get_active_subscription(self, client_id, on_date):
        """Ищем действующий абонемент клиента на нужную дату."""
        for sub in self.subscriptions:
            if sub.client_id == client_id and sub.is_active(on_date):
                return sub
        return None
