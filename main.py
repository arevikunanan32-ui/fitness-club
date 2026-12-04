"""Точка входа: консольное меню ИС «Фитнес-клуб». Запуск: python main.py"""
import logging
from datetime import date

import reports
import transport
from clients import SUBSCRIPTION_TYPES
from demo_data import create_demo
from exceptions import FitnessError

# Журнал работы программы пишется в файл fitness.log (для отладки)
logging.basicConfig(filename="fitness.log", level=logging.DEBUG, encoding="utf-8",
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")

MENU = """
===== ФИТНЕС-КЛУБ =====
1. Показать расписание
2. Добавить клиента
3. Продать абонемент
4. Записать клиента на занятие
5. Отметить посещение
6. Отчёты
7. Транспортная задача (нагрузка залов)
0. Выход
"""


def show_schedule(schedule, bookings):
    for c in schedule.classes.values():
        booked = bookings.count_for_class(c.class_id)
        print(f"№{c.class_id} {c.start:%d.%m %H:%M} {c.title}, {c.hall.name}, "
              f"мест занято {booked} из {c.capacity}")


def sell_subscription(clients, payments):
    client_id = int(input("Номер клиента: "))
    kinds = list(SUBSCRIPTION_TYPES)
    for number, kind in enumerate(kinds, 1):
        print(f"{number}. {kind} - {SUBSCRIPTION_TYPES[kind][0]} руб.")
    kind = kinds[int(input("Выберите абонемент: ")) - 1]
    payment = payments.sell_subscription(client_id, kind, date.today())
    print(f"Оплата принята: {payment.amount} руб.")


def main():
    clients, schedule, bookings, payments = create_demo()
    while True:
        print(MENU)
        choice = input("Ваш выбор: ")
        try:
            if choice == "1":
                show_schedule(schedule, bookings)
            elif choice == "2":
                name = input("ФИО: ")
                phone = input("Телефон: ")
                client = clients.add_client(name, phone)
                print(f"Клиент добавлен, номер {client.client_id}")
            elif choice == "3":
                sell_subscription(clients, payments)
            elif choice == "4":
                client_id = int(input("Номер клиента: "))
                class_id = int(input("Номер занятия: "))
                bookings.book(client_id, class_id)
                print("Запись выполнена")
            elif choice == "5":
                bookings.mark_attended(int(input("Номер записи: ")))
                print("Посещение отмечено")
            elif choice == "6":
                print(reports.attendance_report(schedule, bookings))
                print()
                print(reports.hall_load_report(schedule, bookings))
                print()
                print(reports.revenue_report(payments))
            elif choice == "7":
                transport.run_demo()
            elif choice == "0":
                print("До свидания!")
                break
            else:
                print("Нет такого пункта меню")
        except FitnessError as error:   # наши ошибки: показываем понятное сообщение
            print("Ошибка:", error)
        except ValueError:              # ввели не число
            print("Ошибка: нужно ввести число")


if __name__ == "__main__":
    main()
