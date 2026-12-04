"""Модуль 3: Записи на тренировки.

Здесь интеграция: запись использует клиентов/абонементы (модуль 1)
и расписание (модуль 2).
"""
import logging

from exceptions import (AlreadyBookedError, BookingNotFoundError,
                        ClassFullError, NoSubscriptionError)

log = logging.getLogger("booking")  # журнал для отладки


class Booking:
    """Запись клиента на занятие."""

    def __init__(self, booking_id, client_id, class_id, subscription):
        self.booking_id = booking_id
        self.client_id = client_id
        self.class_id = class_id
        self.subscription = subscription  # с какого абонемента списано занятие
        self.attended = False             # пришёл ли клиент


class BookingService:
    """Запись на занятия."""

    def __init__(self, clients, schedule):
        self.clients = clients      # модуль клиентов
        self.schedule = schedule    # модуль расписания
        self.bookings = []
        self.next_id = 1

    def count_for_class(self, class_id):
        """Сколько человек уже записано на занятие."""
        return sum(1 for b in self.bookings if b.class_id == class_id)

    def book(self, client_id, class_id):
        """Записать клиента. Если нельзя, выбрасываем исключение."""
        self.clients.get_client(client_id)             # есть ли клиент
        gym_class = self.schedule.get_class(class_id)  # есть ли занятие

        # 1. Не записан ли уже
        for b in self.bookings:
            if b.client_id == client_id and b.class_id == class_id:
                raise AlreadyBookedError("Клиент уже записан на это занятие")

        # 2. Контроль вместимости группы
        if self.count_for_class(class_id) >= gym_class.capacity:
            log.warning("Группа %s заполнена", class_id)
            raise ClassFullError(f"На занятии «{gym_class.title}» нет мест")

        # 3. Есть ли действующий абонемент на дату занятия
        sub = self.clients.get_active_subscription(client_id, gym_class.start.date())
        if sub is None:
            log.warning("У клиента %s нет абонемента", client_id)
            raise NoSubscriptionError("Нет действующего абонемента")

        # Всё в порядке: списываем занятие и создаём запись
        sub.visits_left -= 1
        booking = Booking(self.next_id, client_id, class_id, sub)
        self.bookings.append(booking)
        self.next_id += 1
        log.info("Клиент %s записан на занятие %s", client_id, class_id)
        return booking

    def get_booking(self, booking_id):
        for b in self.bookings:
            if b.booking_id == booking_id:
                return b
        raise BookingNotFoundError(f"Запись №{booking_id} не найдена")

    def cancel(self, booking_id):
        """Отменить запись и вернуть занятие на абонемент."""
        booking = self.get_booking(booking_id)
        booking.subscription.visits_left += 1
        self.bookings.remove(booking)
        log.info("Запись %s отменена", booking_id)

    def mark_attended(self, booking_id):
        """Отметить, что клиент пришёл."""
        self.get_booking(booking_id).attended = True
