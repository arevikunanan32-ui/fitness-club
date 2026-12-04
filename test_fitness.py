"""Автотесты. Запуск: python -m unittest -v"""
import unittest
from datetime import date, datetime

import reports
import transport
from booking import BookingService
from clients import ClientStorage
from exceptions import (AlreadyBookedError, ClassFullError, ClientNotFoundError,
                        NoSubscriptionError, UnknownSubscriptionError)
from payments import PaymentService
from schedule import Schedule


class FitnessTestCase(unittest.TestCase):
    def setUp(self):
        """Перед КАЖДЫМ тестом создаём чистые данные."""
        self.clients = ClientStorage()
        self.schedule = Schedule()
        self.bookings = BookingService(self.clients, self.schedule)
        self.payments = PaymentService(self.clients)

        self.anna = self.clients.add_client("Анна", "111")
        self.petr = self.clients.add_client("Пётр", "222")
        self.hall = self.schedule.add_hall("Тестовый зал", 2)   # всего 2 места
        self.yoga = self.schedule.add_class("Йога", self.hall.hall_id,
                                            datetime(2026, 12, 8, 10, 0))
        self.payments.sell_subscription(1, "Месяц 8 занятий", date(2026, 12, 1))
        self.payments.sell_subscription(2, "Месяц 8 занятий", date(2026, 12, 1))


class TestBooking(FitnessTestCase):
    def test_book_success(self):
        booking = self.bookings.book(1, self.yoga.class_id)
        self.assertEqual(self.bookings.count_for_class(self.yoga.class_id), 1)
        self.assertEqual(booking.subscription.visits_left, 7)  # было 8

    def test_class_full(self):
        client3 = self.clients.add_client("Ольга", "333")
        self.payments.sell_subscription(client3.client_id, "Разовое", date(2026, 12, 8))
        self.bookings.book(1, self.yoga.class_id)
        self.bookings.book(2, self.yoga.class_id)
        with self.assertRaises(ClassFullError):     # третьему места нет
            self.bookings.book(client3.client_id, self.yoga.class_id)

    def test_already_booked(self):
        self.bookings.book(1, self.yoga.class_id)
        with self.assertRaises(AlreadyBookedError):
            self.bookings.book(1, self.yoga.class_id)

    def test_no_subscription(self):
        client3 = self.clients.add_client("Ольга", "333")   # без абонемента
        with self.assertRaises(NoSubscriptionError):
            self.bookings.book(client3.client_id, self.yoga.class_id)

    def test_expired_subscription(self):
        late = self.schedule.add_class("Йога", self.hall.hall_id,
                                       datetime(2027, 3, 1, 10, 0))  # абонемент уже кончился
        with self.assertRaises(NoSubscriptionError):
            self.bookings.book(1, late.class_id)

    def test_client_not_found(self):
        with self.assertRaises(ClientNotFoundError):
            self.bookings.book(99, self.yoga.class_id)

    def test_cancel_returns_visit(self):
        booking = self.bookings.book(1, self.yoga.class_id)
        self.bookings.cancel(booking.booking_id)
        self.assertEqual(booking.subscription.visits_left, 8)
        self.assertEqual(self.bookings.count_for_class(self.yoga.class_id), 0)

    def test_visits_run_out(self):
        # исчерпываем занятия на абонементе Анны
        for sub in self.clients.subscriptions:
            if sub.client_id == 1:
                sub.visits_left = 0
        with self.assertRaises(NoSubscriptionError):
            self.bookings.book(1, self.yoga.class_id)


class TestPaymentsAndReports(FitnessTestCase):
    def test_revenue(self):
        text = reports.revenue_report(self.payments)
        self.assertIn("ИТОГО: 6000 руб.", text)   # 2 абонемента по 3000

    def test_unknown_subscription(self):
        with self.assertRaises(UnknownSubscriptionError):
            self.payments.sell_subscription(1, "Несуществующий", date(2026, 12, 1))

    def test_hall_load(self):
        self.bookings.book(1, self.yoga.class_id)
        text = reports.hall_load_report(self.schedule, self.bookings)
        self.assertIn("занято 1 из 2 мест (50%)", text)

    def test_attendance(self):
        booking = self.bookings.book(1, self.yoga.class_id)
        self.bookings.mark_attended(booking.booking_id)
        text = reports.attendance_report(self.schedule, self.bookings)
        self.assertIn("записано 1, пришло 1", text)


class TestTransport(unittest.TestCase):
    def test_northwest_corner_sums(self):
        plan = transport.northwest_corner(transport.SUPPLY, transport.DEMAND)
        for i, row in enumerate(plan):
            self.assertEqual(sum(row), transport.SUPPLY[i])

    def test_optimal_not_worse(self):
        start = transport.northwest_corner(transport.SUPPLY, transport.DEMAND)
        best = transport.solve_transport(transport.SUPPLY, transport.DEMAND, transport.COST)
        self.assertLessEqual(transport.plan_cost(best, transport.COST),
                             transport.plan_cost(start, transport.COST))

    def test_unbalanced(self):
        with self.assertRaises(ValueError):
            transport.solve_transport([5, 5], [3, 3], [[1, 2], [3, 4]])


if __name__ == "__main__":
    unittest.main()
